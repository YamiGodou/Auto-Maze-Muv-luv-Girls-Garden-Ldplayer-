"""Portable automation sessions. Each session owns a worker, reader and ADB target."""

import csv
import hashlib
import json
import re
import subprocess
import threading
import time
import traceback
from collections import Counter, deque
from contextlib import suppress
from copy import deepcopy
from pathlib import Path
from tempfile import NamedTemporaryFile

import cv2

from dataset import Dataset, category
from device import Device
from language import translate
from metrics import Metrics, append_run
from smart import RULESET
from strategy import DEFAULT, INTERVALS, ITEMS, Action, Pilot, next_delay, validate
from vision import ROOT, Reader, Screen
from watchdog import LAUNCHERS, TransitionGuard, Watchdog, backoff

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
        # Consent never enters a settings file, cloned profile or session log.
        self.capacity_alert = 0
        self.cache_path = self.pref.with_suffix(".lvmax.json")
        self.consent = threading.Event()
        self.dataset = Dataset(self.root, key)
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
                try:
                    self.cfg = validate(data)
                    self.cfg["dry"] = DEFAULT["dry"]
                except ValueError:
                    # A damaged Smart field must not reset a valid profile.
                    self.cfg = validate(
                        {k: v for k, v in data.items() if not k.startswith("smart")}
                    )
                    self.cfg["dry"] = True
                    self.log("Lỗi thiết lập Smart · dùng chiến thuật cũ.")
                self.name = str(data.get("profile", self.name))[:32]
            except (ValueError, TypeError, OSError, AttributeError):
                self.log("Lỗi cấu hình. Đang dùng mặc định.")
                self.cfg["dry"] = True

    @staticmethod
    def blank_stats():
        return {
            **Metrics().snapshot(),
            "saved": 0,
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

    def load_maxed(self, serial):
        self.highest_cleared_area = 0
        self.cache_target = hashlib.sha256(target_key(serial).encode()).hexdigest()
        try:
            data = json.loads(self.cache_path.read_text("utf-8"))
            if data["device"] == self.cache_target:
                record = data.get("highest_cleared_area")
                if type(record) is int and record > 0:
                    self.highest_cleared_area = record
                now = time.time()
                return {
                    key: [ttl, end]
                    for key, (ttl, end) in data["items"].items()
                    if key in ITEMS
                    and key[0] != "0"
                    and type(ttl) is int
                    and 1 <= ttl <= 11
                    and now < end <= now + 86400
                }
        except (OSError, ValueError, TypeError, KeyError, AttributeError):
            pass
        return {}

    def save_maxed(self, pilot):
        try:
            save_json(
                self.cache_path,
                {
                    "device": self.cache_target,
                    "items": pilot.maxed,
                    "highest_cleared_area": self.highest_cleared_area,
                },
            )
        except OSError:
            self.log("LvMAX · Cache I/O error")

    def update_area_record(self, pilot, result):
        # Explore was issued only after reading the configured Area in preparation.
        area = pilot.cfg["area"]
        if result != "clear" or not pilot.started_here or area <= self.highest_cleared_area:
            return
        self.highest_cleared_area = area
        pilot.maxed.clear()
        self.save_maxed(pilot)
        self.log(f"LvMAX · New Clear record · Area {area} · cache reset")

    def check_capacity(self, cfg):
        used = self.dataset.used
        if not isinstance(used, int):
            return
        level = int(100 * used / (cfg["limit_mb"] * 1024**2))
        for mark in (80, 95):
            if self.capacity_alert < mark <= level:
                self.capacity_alert = mark
                self.log(f"Data Collection ≥ {mark}%")

    def sample(self, kind, frame, now, device, game, cfg, verified=None):
        """A collection error must never cause an input retry or change the plan."""
        if (
            not self.consent.is_set()
            or self.stop.is_set()
            or self.pause.is_set()
            or not game
            or not self.dataset.due(kind, now)
        ):
            return
        try:
            if (verified or device.package()) != game:
                return
            result = self.dataset.save(kind, frame, now, cfg, self.consent)
            if result == "full":
                self.consent.clear()
                self.log("Đã đạt giới hạn ảnh. Dừng lưu mẫu.")
            elif result == "saved":
                self.stats["saved"] += 1
                self.check_capacity(cfg)
        except (OSError, cv2.error, subprocess.TimeoutExpired):
            self.consent.clear()
            self.log("Không lưu được ảnh mẫu. Đã tắt lưu ảnh.")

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
            self.consent.clear()
            if self.slots is not None:
                self.slots.release(self)
            self.pause.clear()
            if self.stats["state"] not in ("Hoàn tất", "Cần kiểm tra"):
                self.stats["state"] = "Đã dừng"

    def save_run(self, row):
        try:
            with self.lock:
                append_run(self.logs_dir / "runs.csv", row)
        except (OSError, ValueError, csv.Error):
            self.log("Không lưu được lịch sử lượt. Kiểm tra runs.csv.")

    def loop(self, cfg, device):
        metrics = Metrics(self.save_run)
        self.hybrid_stats = Counter()
        status = "error"
        wall_start = time.monotonic() if cfg.get("smart") else None
        try:
            self._play(cfg, device, metrics)
            status = "stopped"
        finally:
            h = self.hybrid_stats
            calls = h["turn"] + h["button"] + h["title"]
            self.log(
                f"Hybrid · uncertain_frames={h['uncertain_frames']} calls={calls} accepted={h['accepted']} "
                f"rejected={calls - h['accepted']} avg_ms={h['ms'] / max(1, calls):.2f} "
                f"turn={h['turn']} button={h['button']} title={h['title']}"
            )
            if metrics.active is not None:
                metrics.finish(time.monotonic(), status)
                self.stats.update(**metrics.snapshot())

            if cfg.get("smart") and not cfg.get("dry", True):
                wall = max(0.001, time.monotonic() - wall_start)
                self.log(
                    f"Smart · {metrics.ore} Ore / {wall:.0f} s · {3600 * metrics.ore / wall:.1f} Ore/h · {metrics.recoveries} ↻"
                )

    def _play(self, cfg, device, metrics):
        pilot = Pilot(cfg)
        cfg = pilot.cfg
        self.dataset = Dataset(self.root, self.key)
        active_delay, wait_delay, battle_delay = INTERVALS[pilot.cfg["performance"]]
        reader = Reader()
        guard = Watchdog() if pilot.smart and not cfg["dry"] else None
        overnight = bool(guard and cfg["recover"] and cfg["smart_overnight"])
        attempt = 0
        while not self.stop.is_set():
            try:
                serial = device.connect()
                self.reserve(serial)
                self.stats["device"] = serial
                self.log("Đã kết nối " + serial)
                break
            except (ConnectionError, subprocess.TimeoutExpired):
                attempt += 1
                if not cfg["recover"] or (
                    attempt >= 4 and not (overnight and cfg["serial"])
                ):
                    raise
                self.log("Đang chờ LDPlayer…")
                if self.stop.wait(backoff(attempt) if overnight else 2):
                    return
        else:
            return
        dry = cfg["dry"]
        self.capacity_alert = 0
        if not dry:
            pilot.maxed = self.load_maxed(serial)
            self.log(f"LvMAX · Cache · {len(pilot.maxed)}")
        self.log(
            "Chỉ quan sát · không gửi thao tác" if dry else "Tự động · F10 để dừng"
        )
        if pilot.smart:
            self.log(
                f"Smart {RULESET} · {pilot.smart.mode} · HP {pilot.smart.hp_floor}% · Ore {pilot.smart.reserve}"
            )
            self.log(
                "Smart · Classic fallback " + ("ON" if cfg["smart_fallback"] else "OFF")
            )
        if overnight:
            self.log("Smart · Overnight")
        self.stats["state"] = "Quan sát" if dry else "Đang chạy"
        start = progress = time.monotonic()
        game = ""
        pause_start = None
        paused_seconds = 0.0
        waiting_since = None
        counted_wait = False
        sample_failed = False
        observed_boss = False
        failures = relaunch = 0
        candidate = previous = preview = None
        repeat = streak = 0
        im = s = None
        size = None
        delay = active_delay
        last_recovery = 0.0
        last_tune = previous_balance = None
        last_area = None
        watching = False
        last_launcher = None
        restarting = False
        candidate_sample = None
        capture_s = 0.0
        banner = None
        transition = TransitionGuard()

        def fail(msg):
            if im is not None and s is not None:
                detail = s.diagnostic()
                detail.update(
                    width=s.size[0],
                    height=s.size[1],
                    last_action=self.stats["last"],
                )
                with suppress(OSError):
                    save_json(self.shots / "last-error.json", detail)
                if "auto_check" in detail:
                    self.log("Auto · " + detail["auto_check"])
                if "event_check" in detail:
                    self.log(
                        "Event · "
                        + " · ".join(
                            f"{k[6:]} {v}"
                            for k, v in detail.items()
                            if k.startswith("event_")
                        )
                    )
                if "relic_check" in detail:
                    self.log(
                        "Relic · "
                        + " · ".join(
                            f"{k[6:]} {v}"
                            for k, v in detail.items()
                            if k.startswith("relic_")
                        )
                    )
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
                metrics.observe(time.monotonic(), "paused")
                self.stats["state"] = "Tạm dừng"
                if pause_start is None:
                    pause_start = time.monotonic()
                candidate = None
                previous_balance = None
                progress = time.monotonic()
                continue
            if pause_start is not None:
                metrics.observe(time.monotonic(), None)
                paused_seconds += time.monotonic() - pause_start
                pause_start = waiting_since = None
            self.stats.update(
                state="Quan sát"
                if dry
                else ("Đang theo dõi" if watching else "Đang chạy"),
                seconds=int(time.monotonic() - start - paused_seconds),
            )
            try:
                if failures:
                    if device.connect() != serial and guard:
                        fail("Thiết bị ADB đã thay đổi.")
                    if guard and game:
                        focus = device.package()
                        if focus and focus != game and focus not in LAUNCHERS:
                            fail(
                                "Ứng dụng Android đã thay đổi. Dừng để tránh bấm nhầm."
                            )
                # Drop the previous full-size buffers before starting another capture.
                im = s = None
                snap_start = time.monotonic()
                im = device.snap()
                cost = min(1.0, max(0.0, time.monotonic() - snap_start))
                capture_s = cost if not capture_s else 0.8 * capture_s + 0.2 * cost
                try:
                    s = Screen(im, reader)
                    s.hybrid_stats = self.hybrid_stats
                except ValueError as exc:
                    fail(str(exc))
                if size is None:
                    size = s.size
                    self.stats["display"] = f"{size[0]} × {size[1]}"
                    self.log("Màn hình " + self.stats["display"])
                elif size != s.size:
                    fail("Độ phân giải đã thay đổi. Kiểm tra LDPlayer rồi chạy lại.")
                a = pilot.decide(s, time.monotonic() - progress)
                now = time.monotonic()
                age = now - progress
                if (
                    guard
                    and pilot.last_purchase is not None
                    and a.code
                    not in (
                        "wait",
                        "blocked",
                        "section",
                        "tab",
                        "max",
                        "buy",
                        "skip_item",
                        "done",
                    )
                ):
                    fail("Mất kết nối khi mua, hãy kiểm tra số dư trước khi tiếp tục.")
                if (
                    guard
                    and restarting
                    and a.code in ("prepare", "open")
                    and metrics.active is not None
                ):
                    a = Action("reentered", "Đã về Maze Dive · kiểm tra lại Area")
                if guard and restarting and a.code == "wait":
                    if s.has("title", "world", threshold=0.74):
                        a = Action(
                            "login",
                            "Vào game bằng phiên đã đăng nhập",
                            (636, 626),
                            delay=5,
                        )
                    elif s.has("home", "gifts"):
                        a = Action("quest", "Mở Quest", (771, 668), delay=2)
                    elif s.has("quest", "maze"):
                        a = Action("maze", "Vào Maze Dive", (1118, 249), delay=2)
                    elif s.has("dive", "selectArea", "prepare") and not pilot.finishing:
                        a = Action("reentered", "Đã về Maze Dive · kiểm tra lại Area")
                if (
                    guard
                    and cfg["recover"]
                    and a.code == "wait"
                    and age >= 5
                    and pilot.last_purchase is None
                ):
                    # Entry and post-result locks bypass normal network recognition.
                    if (pilot.entry or pilot.reward_closed) and (
                        retry := s.retry_network()
                    ):
                        a = Action("retry", "Thử kết nối lại", retry, delay=4)
                    elif (
                        game
                        and not pilot.pending_quit
                        and not s.details.get("area_screen")
                    ):
                        prompt = s.recovery_prompt()
                        if prompt:
                            kind, point = prompt
                            if kind == "account":
                                fail("Cần đăng nhập hoặc xác minh tài khoản.")
                            if kind == "outside":
                                if guard.popup is None:
                                    a = Action(
                                        "dismiss_notice",
                                        "Smart · chạm ngoài thông báo",
                                        point,
                                        kind,
                                    )
                                elif now - guard.popup_time >= 5 and s.same_panel(
                                    guard.popup, popup=True
                                ):
                                    a = Action(
                                        "close_notice",
                                        "Smart · đóng thông báo",
                                        s.close_point,
                                        "×",
                                    )
                            else:
                                a = Action(
                                    "close_notice",
                                    "Smart · đóng thông báo",
                                    point,
                                    kind,
                                )
                if (
                    guard
                    and a.code == "wait"
                    and pilot.entry
                    and s.details.get("area_screen") == "prep"
                    and a.title.startswith("Đội hình")
                ):
                    fail(a.title)
                metrics.observe(now, "wait" if a.code in ("wait", "blocked") else None)
                self.stats["wait_seconds"] = metrics.wait_seconds
                stage = s.details.get("area_screen")
                if stage:
                    area_read = s.details["area_read"]
                    source = s.details.get(
                        "area_reader", "rows" if stage == "list" else "OCR"
                    )
                    observation = stage, area_read, source
                    if observation != last_area:
                        label = {
                            "list": "Select Area (top)",
                            "lobby": "Maze Dive",
                            "prep": "Quest Preparation",
                        }[stage]
                        self.log(
                            f"{label} · Area {cfg['area']} · đọc {area_read or '?'} · {source}"
                        )
                        last_area = observation
                elif a.code in ("complete", "route", "battle"):
                    last_area = None
                boss = pilot.boss or (a.code in ("route", "pick") and a.value == "boss")
                if dry:
                    if a.code in ("route", "pick"):
                        observed_boss = a.value == "boss"
                    elif a.code not in ("skip", "battle", "wait"):
                        observed_boss = False
                    boss = observed_boss
                # Anchor Observe only to a recognized game screen before saving
                # any samples, even when only unknown screens were selected.
                if (
                    dry
                    and self.consent.is_set()
                    and not game
                    and a.code
                    not in ("wait", "retry", "login", "quest", "maze", "blocked")
                ):
                    foreground = device.package()
                    if (
                        foreground
                        and "launcher" not in foreground
                        and not foreground.startswith("com.android.")
                    ):
                        game = foreground
                if a.code != "wait":
                    waiting_since = None
                    counted_wait = False
                balance = s.details.get("ore_remaining")
                if (
                    balance is not None
                    and balance == previous_balance
                    and balance != last_tune
                ):
                    metrics.confirm_balance(now, balance)
                    self.log(f"Tune-up · {balance} Ore · {s.details['balance_reader']}")
                    last_tune = balance
                previous_balance = balance
                point = s.native(a.point)
                if a.code != "buff":
                    pilot.choice = None
                # Smart can keep polling unrecognized screens without unlocking
                # Prepare, repeating an Event choice or retrying a purchase.
                if (
                    pilot.smart
                    and cfg["recover"]
                    and not dry
                    and pilot.last_purchase is None
                    and a.code in ("wait", "battle")
                    and now - progress >= 15
                ):
                    if not watching:
                        self.log("Smart · theo dõi màn hình để tự tiếp tục")
                        watching = True
                    self.stats["state"] = "Đang theo dõi"
                if not watching:
                    if not dry and a.code == "wait" and now - progress > 30:
                        if pilot.entry:
                            fail(
                                "Không xác nhận được màn chuẩn bị. Đã dừng để tránh đổi đội."
                            )
                        if pilot.reward_closed:
                            fail("Chưa xác nhận được Next hoặc bản đồ sau thông báo.")
                    if not dry and time.monotonic() - progress > 100:
                        fail("Không tiến triển sau 100 giây. Kiểm tra nhật ký.")
                if a.code in ("wait", "blocked", "battle"):
                    candidate = None
                    stuck = False
                    if a.code == "wait":
                        if waiting_since is None:
                            waiting_since = now
                        if not counted_wait and now - waiting_since >= 8:
                            counted_wait = stuck = True
                            metrics.failures += 1
                            self.stats["misses"] = metrics.failures
                            self.log("Chưa nhận diện được màn hình sau 8 giây.")
                            if "event_rows" in s.details:
                                self.log(
                                    f"Smart · Event · rows={s.details['event_rows']} · {s.details.get('event_check')}"
                                )
                    failed = (
                        not sample_failed
                        and a.code == "battle"
                        and pilot.skip_count >= 3
                        and now - pilot.last_skip > 8
                    )
                    if failed:
                        sample_failed = True
                    if self.consent.is_set():
                        kind = category(
                            a,
                            boss,
                            cfg,
                            outcome="unconfirmed" if failed else None,
                            stuck=stuck,
                        )
                        self.sample(kind, im, now, device, game, cfg)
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
                        and pilot.last_purchase is None
                        and (relaunch < 2 or overnight)
                        and time.monotonic() - progress > 24
                        and a.code == "wait"
                        and time.monotonic() - last_recovery
                        > (
                            300
                            if overnight and relaunch >= 2 and last_launcher is None
                            else 8
                        )
                    ):
                        last_recovery = time.monotonic()
                        pkg = device.package()
                        if guard and pkg and pkg != game and pkg not in LAUNCHERS:
                            fail(
                                "Ứng dụng Android đã thay đổi. Dừng để tránh bấm nhầm."
                            )
                        confirmed = not guard or pkg == last_launcher
                        last_launcher = pkg if pkg in LAUNCHERS else None
                        if (
                            pkg in LAUNCHERS
                            and confirmed
                            and not self.stop.is_set()
                            and not self.pause.is_set()
                        ):
                            last_launcher = None
                            restarting = bool(guard)
                            device.launch(game)
                            relaunch += 1
                            metrics.recovered()
                            self.log("Mở lại game từ màn hình Android.")
                            progress = time.monotonic()
                            self.stop.wait(6)
                    failures = 0
                    delay = battle_delay if a.code == "battle" else wait_delay
                    # Short polling bursts near transitions only. Slow down during
                    # extended loading and long battles, even in Performance mode.
                    if a.code == "battle" and cfg["skip"] and pilot.skip_count < 3:
                        delay = (
                            max(
                                active_delay,
                                0.15
                                if cfg["performance"] == "performance"
                                and not pilot.skip_count
                                else 0.25,
                            )
                            if now - progress < 6
                            else battle_delay
                        )
                    elif a.code == "wait" and now - progress < 2 and not dry:
                        delay = active_delay
                    elif a.code == "wait" and now - progress > 8:
                        delay = max(wait_delay, 1.0)
                    if watching:
                        delay = 2.0 if now - progress < 60 else 5.0
                    continue
                if dry:
                    if self.consent.is_set():
                        self.sample(category(a, boss, cfg), im, now, device, game, cfg)
                    if a.title != preview:
                        self.log("Dự kiến · " + a.title + " " + str(point))
                        preview = a.title
                    failures = 0
                    continue
                # Require two independent consistent frames. Scroll jitter is never accepted.
                # Even non-purchase actions (MAX, tab changes, skipping a
                # capped item) must agree on the balance after a purchase.
                event_key = (
                    s.smart_event_key
                    if pilot.smart and a.code == "event" and a.value == "option"
                    else None
                )
                notice = a.code in ("dismiss_notice", "close_notice")
                if not transition.ready(a, now, s):
                    candidate = None
                    delay = 0.5 if age < 15 else 2
                    metrics.observe(now, "wait")
                    if age >= 15 and guard and cfg["recover"]:
                        watching = True
                        self.stats["state"] = "Đang theo dõi"
                    continue
                check_panel = (
                    transition.pending(a)
                    or notice
                    or (a.code == "event" and a.value == "next" and guard is not None)
                    or (guard is not None and a.code == "leave")
                )
                if (a, balance, event_key) != candidate or (
                    check_panel and not s.same_panel(candidate_sample, popup=notice)
                ):
                    candidate = (a, balance, event_key)
                    candidate_sample = (
                        s.panel_sample(popup=notice) if check_panel else None
                    )
                    continue
                candidate = None
                exit_retry = False
                if guard:
                    guard.advance(
                        a,
                        s.details,
                        pilot.last_purchase is not None
                        and balance is not None
                        and balance < pilot.last_purchase,
                    )
                    if not guard.allows(a, now, s, cfg["recover"]):
                        if game and now - last_recovery >= 8:
                            last_recovery = now
                            focus = device.package()
                            if focus and focus != game and focus not in LAUNCHERS:
                                fail(
                                    "Ứng dụng Android đã thay đổi. Dừng để tránh bấm nhầm."
                                )
                        key = guard.key(a)
                        if guard.blocked != key:
                            self.log(
                                "Smart · chờ xác nhận rời màn"
                                if a.code == "leave"
                                else "Smart · khóa thao tác lặp"
                            )
                            trail = [code for code, _ in guard.history]
                            self.log(
                                "Smart · " + " → ".join(trail[-32:] + ["⛔ " + a.code])
                            )
                            guard.blocked = key
                        metrics.observe(now, "wait")
                        watching = cfg["recover"]
                        self.stats["state"] = "Đang theo dõi"
                        delay = 2 if age < 60 else 5
                        continue
                    exit_retry = a.code == "leave" and guard.key(a) in guard.history
                if pilot.area_exhausted(a):
                    fail(
                        f"Không xác nhận được Area {cfg['area']}. Đã dừng tìm. Kiểm tra Area đã mở khóa."
                    )
                # Let stale transition frames clear before repeating a tap.
                if (
                    a.point
                    and a == previous
                    and a.code != "skip"
                    and now - progress < 1.0
                ):
                    delay = max(active_delay, 0.20)
                    continue
                pkg = None
                if a.point:
                    pkg = device.package()
                    if not pkg or "launcher" in pkg or pkg.startswith("com.android."):
                        fail("Không xác định được game đang mở trên LDPlayer.")
                    if not game:
                        game = pkg
                    if game != pkg:
                        fail("Ứng dụng Android đã thay đổi. Dừng để tránh bấm nhầm.")
                    repeat = repeat + 1 if previous == a and not guard else 1
                    if repeat > (6 if a.code == "max" else 3):
                        fail("Quá số lần thử · " + a.title)
                    previous = a
                    if self.stop.is_set() or self.pause.is_set():
                        continue
                    try:
                        device.input(point)
                    except (ConnectionError, subprocess.TimeoutExpired):
                        if (
                            pilot.entry
                            or (
                                guard
                                and a.code
                                in ("done", "discard", "dismiss_notice", "close_notice")
                            )
                            or a.code
                            in (
                                "prepare",
                                "start",
                                "relic_obtained",
                                "close_result",
                                "event",
                                "close_auto",
                            )
                        ):
                            fail(
                                "Mất kết nối khi chuyển màn. Kiểm tra game trước khi tiếp tục."
                            )
                        if a.code == "buy":
                            fail(
                                "Mất kết nối khi mua, hãy kiểm tra số dư trước khi tiếp tục."
                            )
                        raise
                transition.sent(a, time.monotonic(), s)
                if guard:
                    guard.sent(a, time.monotonic(), s)
                    if (
                        a.code == "event"
                        and a.value == "next"
                        and pilot.next_point is not None
                    ):
                        metrics.recovered()
                    if exit_retry:
                        self.log("Smart · thử lại Leave 1/1")
                        metrics.recovered()
                    if a.code == "reentered":
                        if metrics.active is not None:
                            metrics.finish(now, "interrupted")
                        pilot.exploring = False
                        pilot.entry = None
                        pilot.verified = False
                        pilot.reward_closed = False
                    if a.code not in (
                        "quest",
                        "maze",
                        "login",
                        "retry",
                        "dismiss_notice",
                        "close_notice",
                    ):
                        restarting = False
                if watching:
                    self.log("Smart · đã nhận diện lại, tiếp tục")
                    watching = False
                progress = time.monotonic()
                if a.code in ("route", "start", "complete"):
                    banner = None
                elif a.code == "battle_end":
                    banner = (
                        s.gray[:200, :].copy()
                        if hasattr(s.gray, "shape") and isinstance(s.gray.shape, tuple)
                        else None
                    )
                elif a.code == "results" and metrics.active is not None:
                    # Optional statistics must never interrupt a committed tap.
                    with suppress(RuntimeError, cv2.error, ValueError):
                        result = s.run_result(banner)
                        if result in ("clear", "defeat"):
                            metrics.active["result"] = result
                    self.update_area_record(pilot, metrics.active["result"])
                    self.log("Search Results · " + metrics.active["result"])
                    if metrics.active["result"] == "unknown":
                        self.log(
                            "Progress · "
                            + str(s.details.get("result_progress", "?"))
                            + " · DEFEAT · "
                            + str(s.details.get("result_defeat", "?"))
                        )
                outcome = metrics.record(
                    pilot, a, progress, balance, s.details.get("relic_method")
                )
                if a.code in ("event", "leave") and s.details.get("hybrid_button"):
                    self.log("Hybrid · button · " + s.details["hybrid_button"])
                    if metrics.active is not None:
                        metrics.active["hybrid_buttons"] += 1
                if a.code == "skip" and "turn_hybrid" in s.details:
                    self.log(f"Hybrid · TURN · {s.details['turn_hybrid']}")
                if len(a.daily_batch) > 1:
                    self.log(f"Daily · {len(a.daily_batch)} × unavailable")
                if a.code == "prepare":
                    self.log("Đã khóa Prepare · chờ Quest Preparation")
                if a.code in ("relic_obtained", "close_result"):
                    self.log(
                        f"Relic · {a.value} · {s.details.get('relic_method', 'layout')}"
                    )
                if a.code == "event" and a.value == "next":
                    self.log(
                        f"Next · y {s.details['event_header']} · score {s.details['event_next']}"
                    )
                if a.code == "start" and (pilot.home_used or pilot.auto_used):
                    self.log("Phục hồi thành công · đã gửi Explore")
                if a.exhausted_tab:
                    self.log("Daily · limit 0 · " + a.title.split(" · ")[1])
                resumed = a.code == "complete" and not pilot.started_here
                pilot.commit(a, s)
                if cfg["spend"] and (
                    a.code == "complete"
                    or (a.code == "skip_item" and a.value in pilot.maxed)
                ):
                    self.save_maxed(pilot)
                preview = None
                self.log(a.title)
                if outcome == "quick":
                    self.log("SKIP · thấy kết quả trong 8 giây")
                elif outcome == "unconfirmed":
                    self.log("SKIP · chưa xác nhận được")
                if self.consent.is_set():
                    kind = category(a, boss, cfg, outcome=outcome)
                    if kind != "skip_failed" or not sample_failed:
                        self.sample(kind, im, now, device, game, cfg, pkg)
                if a.code in ("start", "route", "battle_end", "complete", "results"):
                    sample_failed = False
                if resumed:
                    self.log(f"Resumed Run · {pilot.resumed} · +0")
                elif a.code == "complete" and metrics.last_run:
                    self.log(f"Run {pilot.runs} · {metrics.last_run:.1f} s")
                self.stats.update(
                    **metrics.snapshot(),
                    runs=pilot.runs,
                    earned=metrics.ore,
                    purchases=pilot.purchases,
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
                delay = next_delay(cfg["performance"], a, capture_s)
            except (ConnectionError, subprocess.TimeoutExpired) as e:
                failures += 1
                candidate = None
                previous_balance = None
                if guard and pilot.last_purchase is not None:
                    fail("Mất kết nối khi mua, hãy kiểm tra số dư trước khi tiếp tục.")
                if not cfg["recover"] or (failures > 3 and not overnight):
                    fail(str(e))
                metrics.recovered()
                self.log(f"Kết nối lại ADB · lần {failures}/3")
                if overnight:
                    watching = True
                    metrics.observe(time.monotonic(), "wait")
                self.stats["state"] = "Đang kết nối"
                self.stop.wait(backoff(failures) if overnight else failures * 2)


def main():
    from desktop import run

    run()


if __name__ == "__main__":
    main()
