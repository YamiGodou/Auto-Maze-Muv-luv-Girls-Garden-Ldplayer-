"""Portable automation sessions. Each session owns a worker, reader and ADB target."""

import json
import re
import subprocess
import threading
import time
import traceback
from collections import deque
from contextlib import suppress
from copy import deepcopy
from pathlib import Path
from tempfile import NamedTemporaryFile

import cv2

from device import Device
from language import translate
from strategy import DEFAULT, INTERVALS, Pilot, validate
from vision import ROOT, Reader, Screen

# Avoid multiplying OpenCV's thread count by the number of running instances.
cv2.setNumThreads(1)


def portable(root=ROOT):
    for name in ("config", "logs", "screenshots"):
        try:
            directory = root / name
            directory.mkdir(exist_ok=True)
            with NamedTemporaryFile(dir=directory):
                pass
        except OSError as e:
            raise OSError(
                f"Không ghi được vào {directory}. Hãy giải nén vào thư mục bạn có quyền ghi."
            ) from e


def save_json(path, data):
    path.parent.mkdir(exist_ok=True, parents=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, indent=2, ensure_ascii=False), "utf-8")
    tmp.replace(path)


def target_key(serial):
    # Local ADB may expose one LDPlayer twice (console port N, ADB port N+1).
    if serial.startswith("emulator-"):
        return "127.0.0.1:" + str(int(serial.split("-")[1]) + 1)
    return serial


class Slots:
    def __init__(self):
        self.lock = threading.Lock()
        self.owners = {}

    def reserve(self, serial, owner):
        key = target_key(serial)
        with self.lock:
            if key in self.owners and self.owners[key] is not owner:
                raise ValueError(f"{serial} đang chạy ở một hồ sơ khác.")
            self.owners[key] = owner

    def release(self, owner):
        with self.lock:
            self.owners = {k: v for k, v in self.owners.items() if v is not owner}


class Session:
    def __init__(self, key="settings", root=ROOT, slots=None):
        if not re.fullmatch(r"settings|player-[0-9a-f]{8}", key):
            raise ValueError("Tên hồ sơ không hợp lệ.")
        self.language = "vi"
        self.key = key
        self.root = Path(root)
        self.pref = self.root / "config" / (key + ".json")
        self.logs_dir = self.root / "logs"
        self.shots = self.root / "screenshots"
        if key != "settings":
            self.logs_dir /= key
            self.shots /= key
        self.slots = slots
        self.lock = threading.RLock()
        self.stop = threading.Event()
        self.pause = threading.Event()
        self.logs = deque(maxlen=250)
        self.worker = None
        self.stats = self.blank_stats()
        self.cfg = deepcopy(DEFAULT)
        self.name = "LDPlayer 1"
        if self.pref.exists():
            try:
                data = json.loads(self.pref.read_text("utf-8"))
                self.cfg = validate(data)
                self.name = str(data.get("profile", self.name))[:32]
            except (ValueError, TypeError, OSError, AttributeError):
                self.log("Lỗi cấu hình. Đang dùng mặc định.")
        self.cfg["dry"] = True

    @staticmethod
    def blank_stats():
        return {
            "state": "Sẵn sàng",
            "runs": 0,
            "earned": 0,
            "purchases": 0,
            "seconds": 0,
            "last": "Chưa có tác vụ",
            "device": "",
            "display": "",
        }

    def log(self, msg):
        stamp = time.strftime("%H:%M:%S") + "  "
        line = stamp + msg
        with self.lock:
            self.logs.appendleft(line)
            self.stats["last"] = msg
            with suppress(OSError):
                self.logs_dir.mkdir(exist_ok=True, parents=True)
                path = self.logs_dir / "session.log"
                if path.exists() and path.stat().st_size > 1500000:
                    path.replace(self.logs_dir / "previous.log")
                with path.open("a", encoding="utf-8") as f:
                    f.write(stamp + translate(msg, self.language) + "\n")

    def screenshot(self, im):
        self.shots.mkdir(exist_ok=True, parents=True)
        (self.shots / "last-error.png").write_bytes(
            cv2.imencode(".png", im)[1].tobytes()
        )

    def reserve(self, serial):
        if self.slots is not None:
            self.slots.reserve(serial, self)

    def active(self):
        return bool(self.worker and self.worker.is_alive())

    def snapshot(self):
        with self.lock:
            return {
                **self.stats,
                "logs": list(self.logs),
                "active": self.active(),
                "paused": self.pause.is_set(),
            }

    def save(self, cfg):
        if self.active():
            raise ValueError("Dừng hồ sơ này trước khi thay đổi cấu hình.")
        valid = validate(deepcopy(cfg))
        save_json(self.pref, {**valid, "profile": self.name})
        self.cfg = valid

    def start(self, cfg):
        self.save(cfg)
        self.stop.clear()
        self.pause.clear()
        self.stats = self.blank_stats()
        self.stats["state"] = "Đang kết nối"
        self.worker = threading.Thread(
            target=self.run, args=(deepcopy(self.cfg),), daemon=True, name=self.key
        )
        self.worker.start()

    def toggle_pause(self):
        if self.active() and not self.stop.is_set():
            if self.pause.is_set():
                self.pause.clear()
            else:
                self.pause.set()

    def run(self, cfg):
        try:
            self.loop(cfg, Device(cfg))
        except Exception as e:  # noqa: BLE001 - worker boundary
            self.stats["state"] = "Cần kiểm tra"
            self.log(str(e)[:280])
            with suppress(OSError):
                (self.logs_dir / "error.log").write_text(
                    traceback.format_exc(), "utf-8"
                )
        finally:
            if self.slots is not None:
                self.slots.release(self)
            self.pause.clear()
            if self.stats["state"] not in ("Hoàn tất", "Cần kiểm tra"):
                self.stats["state"] = "Đã dừng"

    def loop(self, cfg, device):
        pilot = Pilot(cfg)
        active_delay, wait_delay, battle_delay = INTERVALS[pilot.cfg["performance"]]
        reader = Reader()
        for attempt in range(4):
            try:
                serial = device.connect()
                self.reserve(serial)
                self.stats["device"] = serial
                self.log("Đã kết nối " + serial)
                break
            except (ConnectionError, subprocess.TimeoutExpired):
                if not cfg["recover"] or attempt == 3:
                    raise
                self.log("Đang chờ LDPlayer…")
                if self.stop.wait(2):
                    return
        dry = cfg["dry"]
        self.log(
            "Chỉ quan sát · không gửi thao tác" if dry else "Tự động · F10 để dừng"
        )
        self.stats["state"] = "Quan sát" if dry else "Đang chạy"
        start = progress = time.monotonic()
        game = ""
        failures = relaunch = 0
        candidate = previous = preview = None
        repeat = streak = 0
        im = s = None
        size = None
        delay = active_delay
        last_recovery = 0.0
        last_tune = None

        def fail(msg):
            if im is not None:
                self.screenshot(im)
                if s is not None:
                    detail = s.diagnostic()
                    detail.update(
                        width=s.size[0],
                        height=s.size[1],
                        last_action=self.stats["last"],
                    )
                    save_json(self.shots / "last-error.json", detail)
                    self.log(
                        "Tune-up / SKIP · "
                        + " · ".join(
                            f"{k} {v}"
                            for k, v in detail.items()
                            if k in ("done", "mult", "ore", "skip", "turn")
                        )
                    )
            raise RuntimeError(msg)

        while not self.stop.wait(delay):
            delay = active_delay
            if self.pause.is_set():
                self.stats["state"] = "Tạm dừng"
                candidate = None
                progress = time.monotonic()
                continue
            self.stats.update(
                state="Quan sát" if dry else "Đang chạy",
                seconds=int(time.monotonic() - start),
            )
            try:
                if failures:
                    device.connect()
                # Drop the previous full-size buffers before starting another capture.
                im = s = None
                im = device.snap()
                try:
                    s = Screen(im, reader)
                except ValueError as exc:
                    fail(str(exc))
                if size is None:
                    size = s.size
                    self.stats["display"] = f"{size[0]} × {size[1]}"
                    self.log("Màn hình " + self.stats["display"])
                elif size != s.size:
                    fail("Độ phân giải đã thay đổi. Kiểm tra LDPlayer rồi chạy lại.")
                a = pilot.decide(s)
                if s.details.get("balance_reader"):
                    tune = (
                        s.details.get("ore_remaining"),
                        s.details.get("balance_reader"),
                    )
                    if tune != last_tune:
                        self.log(
                            f"Tune-up · {tune[0] if tune[0] is not None else '?'} Ore · {tune[1]}"
                        )
                        last_tune = tune
                point = s.native(a.point)
                if a.code != "buff":
                    pilot.choice = None
                if not dry and time.monotonic() - progress > 100:
                    fail("Không tiến triển sau 100 giây. Đã lưu last-error.png.")
                if a.code in ("wait", "blocked", "battle"):
                    candidate = None
                    if a.title != preview:
                        self.log(a.title)
                        preview = a.title
                    if (
                        a.code == "blocked"
                        and time.monotonic() - progress > 12
                        and not dry
                    ):
                        fail("Ore chưa giảm. Dừng để tránh mua lặp.")
                    if (
                        not dry
                        and cfg["recover"]
                        and game
                        and relaunch < 2
                        and time.monotonic() - progress > 24
                        and a.code == "wait"
                        and time.monotonic() - last_recovery > 8
                    ):
                        last_recovery = time.monotonic()
                        pkg = device.package()
                        if (
                            pkg
                            in (
                                "com.android.launcher3",
                                "com.android.launcher",
                                "com.ldmnq.launcher3",
                                "com.ldplayer.launcher",
                            )
                            and not self.stop.is_set()
                            and not self.pause.is_set()
                        ):
                            device.launch(game)
                            relaunch += 1
                            self.log("Mở lại game từ màn hình Android.")
                            progress = time.monotonic()
                            self.stop.wait(6)
                    failures = 0
                    delay = battle_delay if a.code == "battle" else wait_delay
                    continue
                if dry:
                    if a.title != preview:
                        self.log("Dự kiến · " + a.title + " " + str(point))
                        preview = a.title
                    failures = 0
                    continue
                # Require two independent consistent frames. Scroll jitter is never accepted.
                if a != candidate:
                    candidate = a
                    continue
                candidate = None
                if a.point:
                    pkg = device.package()
                    if not pkg or "launcher" in pkg or pkg.startswith("com.android."):
                        fail("Không xác định được game đang mở trên LDPlayer.")
                    if not game:
                        game = pkg
                    if game != pkg:
                        fail("Ứng dụng Android đã thay đổi. Dừng để tránh bấm nhầm.")
                    repeat = repeat + 1 if previous == a else 1
                    if repeat > (6 if a.code == "max" else 3):
                        fail("Quá số lần thử · " + a.title)
                    previous = a
                    if self.stop.is_set() or self.pause.is_set():
                        continue
                    try:
                        device.input(point)
                    except (ConnectionError, subprocess.TimeoutExpired):
                        if a.code == "buy":
                            fail(
                                "Mất kết nối khi mua, hãy kiểm tra số dư trước khi tiếp tục."
                            )
                        raise
                pilot.commit(a)
                progress = time.monotonic()
                preview = None
                self.log(a.title)
                self.stats.update(
                    runs=pilot.runs, earned=pilot.earned, purchases=pilot.purchases
                )
                if a.code == "complete" and cfg["runs"] and pilot.runs >= cfg["runs"]:
                    self.stats["state"] = "Hoàn tất"
                    self.log("Đủ số lượt yêu cầu.")
                    return
                if a.code == "complete":
                    last_tune = None
                    relaunch = streak = 0
                streak += 1
                if streak > 460:
                    fail("Chưa kết thúc lượt sau 460 bước, hãy kiểm tra màn hình.")
                failures = 0
                delay = max(active_delay, a.delay)
            except (ConnectionError, subprocess.TimeoutExpired) as e:
                failures += 1
                candidate = None
                if not cfg["recover"] or failures > 3:
                    fail(str(e))
                self.log(f"Kết nối lại ADB · lần {failures}/3")
                self.stop.wait(failures * 2)


def main():
    from desktop import run

    run()


if __name__ == "__main__":
    main()
