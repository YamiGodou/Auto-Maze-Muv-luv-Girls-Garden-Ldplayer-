"""MazePilot local desktop controller. All actions go through one worker."""

import ctypes
import json
import os
import secrets
import subprocess
import threading
import time
import traceback
import webbrowser
from collections import deque
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import cv2

from device import Device
from strategy import DEFAULT, ITEMS, LABEL, Pilot, validate
from vision import ROOT, Reader, Screen

DATA = Path(os.getenv("LOCALAPPDATA", str(ROOT))) / "MazePilot"
DATA.mkdir(parents=True, exist_ok=True)
PREF = DATA / "settings.json"
TOKEN = secrets.token_urlsafe(32)


class Session:
    def __init__(self):
        self.lock = threading.RLock()
        self.stop = threading.Event()
        self.pause = threading.Event()
        self.logs = deque(maxlen=160)
        self.worker = None
        self.stats = {
            "state": "Sẵn sàng",
            "runs": 0,
            "earned": 0,
            "purchases": 0,
            "seconds": 0,
            "last": "Chưa có tác vụ",
        }
        self.cfg = dict(DEFAULT)
        if PREF.exists():
            try:
                self.cfg = validate(json.loads(PREF.read_text("utf-8")))
            except (ValueError, TypeError, OSError, AttributeError):
                self.log("Cấu hình lỗi, dùng mặc định.")
        self.cfg["dry"] = True

    def log(self, msg):
        line = time.strftime("%H:%M:%S") + "  " + msg
        with self.lock:
            self.logs.appendleft(line)
            self.stats["last"] = msg
        try:
            path = DATA / "session.log"
            if path.exists() and path.stat().st_size > 1500000:
                path.replace(DATA / "previous.log")
            with path.open("a", encoding="utf-8") as f:
                f.write(line + "\n")
        except OSError:
            pass

    def active(self):
        return bool(self.worker and self.worker.is_alive())

    def command(self, op, raw):
        if op == "scan":
            if self.active():
                raise ValueError("Dừng tác vụ trước khi quét thiết bị.")
            return {"devices": Device(validate(raw)).scan()}
        with self.lock:
            if op in ("save", "start"):
                if self.active():
                    raise ValueError("Đã có một phiên đang chạy.")
                cfg = validate(raw)
                PREF.with_suffix(".tmp").write_text(json.dumps(cfg, indent=2), "utf-8")
                PREF.with_suffix(".tmp").replace(PREF)
                self.cfg = cfg
                if op == "start":
                    self.stop.clear()
                    self.pause.clear()
                    self.stats.update(
                        state="Đang kết nối", runs=0, earned=0, purchases=0, seconds=0
                    )
                    self.worker = threading.Thread(
                        target=self.run, args=(cfg,), daemon=True
                    )
                    self.worker.start()
                else:
                    self.log("Đã lưu thiết lập.")
            elif op == "pause" and self.active():
                if self.pause.is_set():
                    self.pause.clear()
                else:
                    self.pause.set()
            elif op == "stop":
                self.stop.set()
            elif op == "init":
                return {"cfg": self.cfg, "items": ITEMS, "labels": LABEL}
            return dict(
                **self.stats,
                logs=list(self.logs),
                active=self.active(),
                paused=self.pause.is_set(),
            )

    def run(self, cfg):
        try:
            self.loop(cfg, Device(cfg))
        except Exception as e:  # noqa: BLE001 - worker or HTTP boundary
            self.stats["state"] = "Cần kiểm tra"
            self.log(str(e)[:280])
            (DATA / "error.log").write_text(traceback.format_exc(), "utf-8")
        finally:
            self.pause.clear()
            if self.stats["state"] not in ("Hoàn tất", "Cần kiểm tra"):
                self.stats["state"] = "Đã dừng"

    def loop(self, cfg, device):
        pilot = Pilot(cfg)
        reader = Reader()
        for attempt in range(4):
            try:
                self.log("Đã kết nối " + device.connect())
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
        im = None

        def fail(msg):
            if im is not None:
                cv2.imencode(".png", im)[1].tofile(str(DATA / "last-error.png"))
            raise RuntimeError(msg)

        while not self.stop.wait(0.27):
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
                im = device.snap()
                s = Screen(im, reader)
                a = pilot.decide(s)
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
                    ):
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
                    continue
                if dry:
                    if a.title != preview:
                        self.log("Dự kiến · " + a.title + " " + str(a.point))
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
                        device.input(a.point)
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
                    relaunch = streak = 0
                streak += 1
                if streak > 460:
                    fail("Chưa kết thúc lượt sau 460 bước, hãy kiểm tra màn hình.")
                failures = 0
                self.stop.wait(a.delay)
            except (ConnectionError, subprocess.TimeoutExpired) as e:
                failures += 1
                candidate = None
                if not cfg["recover"] or failures > 3:
                    fail(str(e))
                self.log(f"Kết nối lại ADB · lần {failures}/3")
                self.stop.wait(failures * 2)


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def respond(self, data, kind="application/json", status=200):
        body = data if isinstance(data, bytes) else json.dumps(data).encode()
        self.send_response(status)
        self.send_header("Content-Type", kind + "; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header(
            "Content-Security-Policy",
            "default-src 'self'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; frame-ancestors 'none'; base-uri 'none'",
        )
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/":
            return self.respond((ROOT / "index.html").read_bytes(), "text/html")
        self.send_error(404)

    def do_POST(self):
        origin = "http://127.0.0.1:" + str(self.server.server_port)
        if (
            self.path != "/api"
            or self.headers.get("Origin") != origin
            or not secrets.compare_digest(self.headers.get("X-Session", ""), TOKEN)
        ):
            return self.send_error(403)
        try:
            n = int(self.headers["Content-Length"])
            if not 0 < n <= 16384:
                raise ValueError("Yêu cầu không hợp lệ.")
            payload = json.loads(self.rfile.read(n))
            self.server.heartbeat = time.monotonic()
            if payload["op"] == "exit":
                self.server.controller.stop.set()
                self.server.quit.set()
                return self.respond({})
            result = self.server.controller.command(
                payload["op"], payload.get("cfg", {})
            )
            self.respond(result)
        except Exception as e:  # noqa: BLE001 - worker or HTTP boundary
            self.respond({"error": str(e)}, status=400)


def main():
    controller = Session()
    with ThreadingHTTPServer(("127.0.0.1", 0), Handler) as server:
        server.controller = controller
        server.quit = threading.Event()
        server.heartbeat = time.monotonic()
        threading.Thread(target=server.serve_forever, daemon=True).start()
        url = f"http://127.0.0.1:{server.server_port}/#{TOKEN}"
        if os.name == "nt":
            os.startfile(url)
        else:
            webbrowser.open(url)
        while not server.quit.wait(0.08):
            if os.name == "nt" and ctypes.windll.user32.GetAsyncKeyState(0x79) & 0x8000:
                controller.stop.set()
            if time.monotonic() - server.heartbeat > 100:
                break
        controller.stop.set()
        if controller.worker:
            controller.worker.join(timeout=12)
        server.shutdown()


if __name__ == "__main__":
    try:
        main()
    except Exception:
        (DATA / "error.log").write_text(traceback.format_exc(), "utf-8")
        raise
