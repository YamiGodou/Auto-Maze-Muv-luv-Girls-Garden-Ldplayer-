"""Reproducible portable distribution. Build with Python 3.12 and Zig 0.13.0."""

import hashlib
import os
import shutil
import subprocess
import sys
import urllib.request
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parent
CACHE = ROOT / "cache"
OUT = ROOT / "dist" / "MazePilot"
SHA = {
    "PySide6_Essentials-6.8.3-cp39-abi3-win_amd64.whl": "3c0fae5550aff69f2166f46476c36e0ef56ce73d84829eac4559770b0c034b07",
    "shiboken6-6.8.3-cp39-abi3-win_amd64.whl": "bca3a94513ce9242f7d4bbdca902072a1631888e0aa3a8711a52cc5dbe93588f",
    "embed.zip": "4acbed6dd1c744b0376e3b1cf57ce906f9dc9e95e68824584c8099a63025a3c3",
    "eng.traineddata": "7d4322bd2a7749724879683fc3912cb542f19906c83bcc1a52132556427170b2",
    "numpy-1.26.4-cp312-cp312-win_amd64.whl": "08beddf13648eb95f8d867350f6a018a4be2e5ad54c8d8caed89ebca558b2818",
    "opencv_python_headless-4.11.0.86-cp37-abi3-win_amd64.whl": "6c304df9caa7a6a5710b91709dd4786bf20a74d57672b3c31f7033cc638174ca",
    "tesserocr-2.13.0-cp312-cp312-win_amd64.whl": "2659f0ebd5b203e976a738140e1f9ccb25bb22cb672aa6a6efb809ae348551fd",
}


def fetch(path, url):
    if not path.exists():
        path.parent.mkdir(exist_ok=True, parents=True)
        urllib.request.urlretrieve(url, path)
    verify(path)


def verify(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA[path.name]:
        raise ValueError("SHA-256 mismatch: " + str(path))


def include(name):
    # No video decoder or web engine is used for ADB snapshots or Qt Widgets.
    if name.startswith("cv2/opencv_videoio_ffmpeg"):
        return False
    if not name.startswith("PySide6/"):
        return True
    file = name.split("/", 1)[1]
    return file in {
        "__init__.py",
        "_config.py",
        "_git_pyside_version.py",
        "Qt6Core.dll",
        "Qt6Gui.dll",
        "Qt6Widgets.dll",
        "QtCore.pyd",
        "QtGui.pyd",
        "QtWidgets.pyd",
        "pyside6.abi3.dll",
        "plugins/platforms/qwindows.dll",
        "plugins/platforms/qoffscreen.dll",
        "plugins/imageformats/qico.dll",
        "concrt140.dll",
    } or file.startswith(("msvcp", "vcruntime", "support/", "LICENSE"))


def unpack(runtime):
    for name in SHA:
        if name.endswith((".zip", ".whl")):
            verify(CACHE / name)
            with ZipFile(CACHE / name) as archive:
                archive.extractall(
                    runtime, [n for n in archive.namelist() if include(n)]
                )
    (runtime / "python312._pth").write_text("python312.zip\n.\n..\n", encoding="ascii")


def main():
    os.chdir(ROOT)
    model = ROOT / "tessdata" / "eng.traineddata"
    fetch(
        model,
        "https://raw.githubusercontent.com/tesseract-ocr/tessdata_fast/4.1.0/eng.traineddata",
    )
    if "--ocr-only" in sys.argv:
        return
    if OUT.exists():
        raise FileExistsError("Move dist/MazePilot to a backup before rebuilding.")
    fetch(
        CACHE / "embed.zip",
        "https://www.python.org/ftp/python/3.12.10/python-3.12.10-embed-amd64.zip",
    )
    if not all((CACHE / w).is_file() for w in SHA if w.endswith(".whl")):
        subprocess.run(
            [
                sys.executable,
                "-m",
                "pip",
                "download",
                "--no-deps",
                "--only-binary=:all:",
                "--platform",
                "win_amd64",
                "--python-version",
                "312",
                "--implementation",
                "cp",
                "-r",
                "requirements.txt",
                "-d",
                str(CACHE),
            ],
            check=True,
        )
    runtime = OUT / "runtime"
    unpack(runtime)
    for folder in ("config", "logs", "screenshots"):
        (OUT / folder).mkdir()
    shutil.copy(ROOT / "assets" / "icon.png", OUT / "config" / "icon.png")
    (OUT / "tessdata").mkdir()
    shutil.copy(model, OUT / "tessdata")
    shutil.copytree(ROOT / "docs", OUT / "docs")
    for filename in (
        "app.ico",
        "app.py",
        "updates.py",
        "test_updates.py",
        "boot.py",
        "device.py",
        "strategy.py",
        "smart.py",
        "watchdog.py",
        "test_watchdog.py",
        "test_smart.py",
        "vision.py",
        "test_pilot.py",
        "features.json",
        "digits.json",
        "area_digits.json",
        "language.py",
        "dataset.py",
        "metrics.py",
        "test_privacy.py",
        "CHANGELOG.md",
        "desktop.py",
        "style.py",
        "test_desktop.py",
        "LGPL-3",
        "GPL-3",
        "README.md",
        "NOTICE.txt",
        "Apache-2.0.txt",
    ):
        shutil.copy(ROOT / filename, OUT)
    subprocess.run(
        [
            os.getenv("ZIG", "zig"),
            "cc",
            "-target",
            "x86_64-windows-gnu",
            "-Os",
            "-s",
            "-municode",
            "-Wl,--subsystem,windows",
            "launcher.c",
            "resources.rc",
            "-luser32",
            "-o",
            str(OUT / "MazePilot.exe"),
        ],
        check=True,
    )
    shutil.make_archive(str(OUT) + "-0.10.1-win64", "zip", OUT.parent, OUT.name)


if __name__ == "__main__":
    main()
