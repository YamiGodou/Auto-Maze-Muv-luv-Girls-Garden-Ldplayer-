"""Windows portable entry point. Keep diagnostics next to the executable."""

import ctypes
import os
import sys
import traceback
from pathlib import Path

check = "--check" in sys.argv
try:
    os.chdir(Path(__file__).resolve().parent)
    if check:
        sys.argv += ["-platform", "offscreen"]
    from desktop import run

    if check:
        from tempfile import TemporaryDirectory

        from PySide6.QtWidgets import QApplication

        from desktop import Window
        from strategy import ITEMS
        from vision import Reader

        qt = QApplication(sys.argv)
        qt.setStyle("Fusion")
        reader = Reader()
        assert len(ITEMS) == 44
        with TemporaryDirectory(dir=".") as folder:
            win = Window(Path(folder))
            for i in range(win.pages.count()):
                win.visit(i)
                qt.processEvents()
                assert not win.grab().isNull()
            win.close()
        Path("check.txt").write_text(
            "OK: MazePilot 0.10.1, Qt Widgets, OpenCV, OCR, 44 items", "utf-8"
        )
    else:
        run()
except Exception:
    if check:
        Path("check.txt").write_text(traceback.format_exc(), "utf-8")
    else:
        ctypes.windll.user32.MessageBoxW(None, traceback.format_exc(), "MazePilot", 16)
    raise
