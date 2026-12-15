import ctypes
import sys
import traceback
from pathlib import Path

check = "--check" in sys.argv
try:
    import os

    import app

    if check:
        reader = app.Reader()
        assert len(app.ITEMS) == 42
        Path("check.txt").write_text(
            "OK: Python, NumPy, OpenCV, OCR, item catalog", "utf-8"
        )
    else:
        os.chdir(Path(__file__).resolve().parent)
        app.main()
except Exception:
    if check:
        Path("check.txt").write_text(traceback.format_exc(), "utf-8")
    else:
        ctypes.windll.user32.MessageBoxW(None, traceback.format_exc(), "MazePilot", 16)
    raise
