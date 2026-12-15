"""ADB transport. No root or changes to LDPlayer settings."""

import os
import re
import shutil
import subprocess
from pathlib import Path

import cv2
import numpy as np


def locate(given=""):
    if given:
        path = Path(given.strip().strip('"'))
        if (
            not path.is_absolute()
            or path.name.lower() not in ("adb.exe", "adb")
            or str(path).startswith(("\\\\", "//"))
            or not path.is_file()
        ):
            raise ValueError("Hãy điền đường dẫn tuyệt đối tới adb.exe của LDPlayer.")
        return str(path)
    if os.name == "nt":
        for drive in "CDEFGHI":
            for folder in (
                "LDPlayer/LDPlayer9",
                "LDPlayer9",
                "LDPlayer/LDPlayer4.0",
                "Program Files/LDPlayer/LDPlayer9",
            ):
                path = Path(drive + ":/") / folder / "adb.exe"
                if path.is_file():
                    return str(path)
    path = shutil.which("adb")
    if path:
        return path
    raise ValueError("Chưa tìm thấy ADB. Chọn tệp adb.exe trong thư mục LDPlayer.")


class Device:
    def __init__(self, cfg):
        self.adb = locate(cfg["adb"])
        self.serial = cfg["serial"].strip()
        if self.serial and not re.fullmatch(
            r"(?:emulator-|127\.0\.0\.1:)\d{1,5}", self.serial
        ):
            raise ValueError(
                "Chỉ hỗ trợ LDPlayer cục bộ, ví dụ emulator-5554 hoặc 127.0.0.1:5555."
            )

    def run(self, *args, timeout=9):
        p = subprocess.run(
            [self.adb, *args],
            check=False,
            capture_output=True,
            timeout=timeout,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        )
        if p.returncode:
            raise ConnectionError(
                p.stderr.decode(errors="replace")[:230] or "Lỗi lệnh ADB."
            )
        return p.stdout

    def scan(self):
        if self.serial.startswith("127.0.0.1:"):
            self.run("connect", self.serial)
        out = self.run("devices").decode(errors="replace")
        return re.findall(
            r"^((?:emulator-|127\.0\.0\.1:)\d+)\s+device\b", out, re.MULTILINE
        )

    def connect(self):
        ids = self.scan()
        if not self.serial and len(ids) == 1:
            self.serial = ids[0]
        if self.serial not in ids:
            raise ConnectionError(
                "Chọn đúng máy trong Kết nối. Kiểm tra Local ADB và khởi động lại LDPlayer."
            )
        return self.serial

    def send(self, *args):
        return self.run("-s", self.serial, *args)

    def snap(self):
        png = self.send("exec-out", "screencap", "-p")
        if not png.startswith(b"\x89PNG"):
            raise ConnectionError("ADB không trả về ảnh PNG.")
        im = cv2.imdecode(np.frombuffer(png, np.uint8), cv2.IMREAD_COLOR)
        if im is None:
            raise ConnectionError("Không giải mã được ảnh từ LDPlayer.")
        return im

    def package(self):
        data = self.send("shell", "dumpsys", "window", "windows").decode(
            errors="replace"
        )
        result = re.search(r"mCurrentFocus=.*?\s([\w.]+)/", data)
        if not result:
            data = self.send("shell", "dumpsys", "activity", "activities").decode(
                errors="replace"
            )
            result = re.search(
                r"(?:mResumedActivity|topResumedActivity).*?\s([\w.]+)/", data
            )
        return result[1] if result else ""

    def launch(self, package):
        if not re.fullmatch(r"[a-zA-Z][\w.]+", package):
            raise ValueError("Không đọc được tên gói game.")
        self.send(
            "shell",
            "monkey",
            "-p",
            package,
            "-c",
            "android.intent.category.LAUNCHER",
            "1",
        )

    def input(self, point):
        if len(point) not in (2, 5) or any(type(n) is not int or n < 0 for n in point):
            raise ValueError("Lệnh chạm không hợp lệ.")
        self.send(
            "shell", "input", "tap" if len(point) == 2 else "swipe", *map(str, point)
        )
