"""Headless Qt and portable storage smoke tests. No live Android input."""

import json
import os
import sys
import threading
import time
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import Mock, patch

import numpy as np
from PySide6.QtCore import QModelIndex
from PySide6.QtWidgets import QAbstractItemView, QApplication

from app import Session, Slots
from desktop import Window
from strategy import DEFAULT
from vision import Screen


class SessionTests(unittest.TestCase):
    def test_coordinates(self):
        frame = Screen(np.zeros((1080, 1920, 3), np.uint8), None)
        self.assertEqual(frame.native((500, 310)), (750, 465))
        self.assertEqual(
            frame.native((60, 75, 888, 222, 415)), (90, 113, 1332, 333, 415)
        )
        with self.assertRaises(ValueError):
            frame.native((1280, 520))

    def test_duplicate_device(self):
        locks = Slots()
        a, b = Session(slots=locks), Session(slots=locks)
        a.reserve("emulator-5554")
        with self.assertRaises(ValueError):
            b.reserve("127.0.0.1:5555")
        b.reserve("emulator-5556")
        locks.release(a)
        b.reserve("127.0.0.1:5555")

    def test_polling_modes(self):
        for mode, interval in (
            ("eco", 0.85),
            ("balanced", 0.30),
            ("performance", 0.10),
        ):
            with TemporaryDirectory() as folder:
                session = Session(root=Path(folder))
                session.stop.wait = Mock(side_effect=[False, True])
                device = Mock()
                device.connect.return_value = "emulator-5554"
                device.snap.return_value = np.zeros((720, 1280, 3), np.uint8)
                session.loop(dict(DEFAULT, dry=True, performance=mode), device)
                delays = [call.args[0] for call in session.stop.wait.call_args_list]
                self.assertEqual(delays[0], interval)
                self.assertGreater(delays[1], interval)
                device.input.assert_not_called()

    def test_error_diagnostics_without_images(self):
        with TemporaryDirectory() as root:
            base = Path(root)
            with patch.dict(os.environ, {"LOCALAPPDATA": str(base / "unused")}):
                session = Session(root=base)
                session.stop.wait = Mock(return_value=False)
                d = Mock()
                d.connect.return_value = "emulator-5554"
                d.snap.side_effect = [
                    np.zeros(size, np.uint8)
                    for size in [(720, 1280, 3), (1080, 1920, 3)]
                ]
                with self.assertRaisesRegex(RuntimeError, "Độ phân giải"):
                    session.loop(DEFAULT, d)
                d.input.assert_not_called()
                self.assertFalse(list(base.rglob("*.png")))
                self.assertFalse((base / "dataset").exists())
                details = json.loads(
                    (base / "screenshots/last-error.json").read_text("utf-8")
                )
                self.assertEqual(details["width"], 1920)
                self.assertIn("done", details)
                self.assertTrue((base / "logs/session.log").exists())
                self.assertFalse((base / "unused").exists())


class Desktop(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.qt = QApplication.instance() or QApplication(
            [sys.argv[0], "-platform", "offscreen"]
        )
        cls.qt.setStyle("Fusion")

    def setUp(self):
        self.tmp = TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.win = Window(self.root)
        self.qt.processEvents()

    def tearDown(self):
        self.win.close()
        self.qt.processEvents()
        self.tmp.cleanup()

    def test_smart_tab_is_independent(self):
        w = self.win
        w.visit(1)
        before = w.read()
        w.smart_tab.click()
        self.assertEqual(before, w.read())
        with patch("desktop.QDialog.exec") as show:
            w.smart_help.click()
            show.assert_called_once()
        w.smart.click()
        w.smart_mode.setCurrentIndex(w.smart_mode.findData("ore"))
        w.smart_hp.setValue(47)
        w.smart_ore.setValue(2000)
        w.smart_fallback.click()
        w.smart_overnight.click()
        self.assertFalse(w.smart_mode.isEnabled())
        self.assertEqual(w.smart_mode.currentText(), "An toàn")
        self.assertEqual(w.read()["smart_mode"], "ore")
        self.assertTrue(w.read()["smart_overnight"])
        w.classic_tab.click()
        cfg = w.read()
        self.assertTrue(cfg["smart"])
        self.assertEqual(cfg["routes"], before["routes"])
        w.save()
        w.close()
        self.win = Window(self.root)
        self.assertEqual(self.win.read(), cfg)
        self.win.classic_use.click()
        self.assertFalse(self.win.read()["smart"])

    def test_run_history_and_export(self):
        w = self.win
        w.current.save_run(
            {
                "started": "2026-01-01T12:00:00",
                "area": 60,
                "status": "complete",
                "settled_ore": 0,
                "ore_min": None,
            }
        )
        with patch("desktop.QDialog.exec") as show:
            w.show_runs()
            show.assert_called_once()
        dest = self.root / "sample.csv"
        with patch("desktop.QFileDialog.getSaveFileName", return_value=(str(dest), "")):
            w.export_runs()
        source = w.current.logs_dir / "runs.csv"
        self.assertEqual(dest.read_bytes(), source.read_bytes())
        with (
            patch(
                "desktop.QFileDialog.getSaveFileName", return_value=(str(source), "")
            ),
            patch.object(w, "warn") as warn,
        ):
            w.export_runs()
            warn.assert_called_once()

    def test_pages(self):
        w = self.win
        for i in range(6):
            w.nav[i].click()
            self.qt.processEvents()
            self.assertEqual(w.pages.currentIndex(), i)
            self.assertFalse(w.grab().isNull())
        w.theme_btn.click()
        self.assertTrue(w.dark)
        w.close()
        self.win = Window(self.root)
        self.assertTrue(self.win.dark)

    def test_language_night_and_mode(self):
        w = self.win
        w.visit(2)
        w.items.add.click()
        w.skip.click()
        w.performance.setCurrentIndex(0)
        cfg = w.read()
        w.current.log("Dự kiến · Đổi hệ số mua sang MAX (1242, 124)")
        w.language_btn.click()
        self.assertEqual(w.title.text(), "Spend Ore")
        self.assertIn("Switch multiplier to MAX", w.logbox.toPlainText())
        self.assertEqual(w.read(), cfg)
        self.assertEqual(w.start.text(), "Start")
        w.theme_btn.click()
        w.theme_btn.click()
        self.assertTrue(w.night)
        self.assertIn("#000000", self.qt.styleSheet())
        w.save_btn.click()
        self.assertIn(
            "Settings saved", (self.root / "logs/session.log").read_text("utf-8")
        )
        w.close()
        self.win = w = Window(self.root)
        self.assertTrue(w.night)
        self.assertEqual(w.lang, "en")
        self.assertEqual(w.read(), cfg)
        w.language_btn.click()
        self.assertEqual(w.start.text(), "Bắt đầu")
        w.theme_btn.click()
        self.assertFalse(w.dark)
        self.assertFalse(w.night)

    def test_tune_catalog(self):
        order = self.win.items
        order.fill([])
        seen = []
        for i in range(4):
            order.group.setCurrentIndex(i)
            for j in range(order.subgroup.count()):
                order.subgroup.setCurrentIndex(j)
                seen.extend(
                    order.catalog.itemData(k) for k in range(order.catalog.count())
                )
        self.assertEqual(len(set(seen)), 44)
        order.group.setCurrentIndex(0)
        for j, name in [(2, "Update Disc"), (3, "Update Unit")]:
            order.subgroup.setCurrentIndex(j)
            self.assertEqual(order.catalog.currentText(), name)
            order.add.click()
            self.assertFalse(order.add.isEnabled())
        self.assertEqual(order.keys(), ["020", "030"])

    def test_reorder_model(self):
        w = self.win
        for order in (w.items, w.routes, w.buffs):
            self.assertEqual(
                order.list.dragDropMode(), QAbstractItemView.DragDropMode.InternalMove
            )
            keys = order.keys()
            root = QModelIndex()
            self.assertTrue(order.list.model().moveRow(root, 0, root, len(keys)))
            self.qt.processEvents()
            self.assertEqual(order.keys(), keys[1:] + keys[:1])
            self.assertTrue(order.list.item(0).text().startswith("01"))
            self.assertEqual(order.list.item(0).toolTip(), order.names[keys[1]])
        cfg = w.read()
        w.save_btn.click()
        w.close()
        self.win = Window(self.root)
        self.assertEqual(self.win.read(), cfg)

    @patch("desktop.QMessageBox.question")
    def test_session_consent(self, question):
        from PySide6.QtWidgets import QMessageBox

        w = self.win
        w.visit(5)
        self.assertFalse(w.collect.isChecked())
        question.return_value = QMessageBox.StandardButton.No
        w.collect.click()
        self.assertFalse(w.current.consent.is_set())
        self.assertFalse(w.collect.isChecked())
        question.return_value = QMessageBox.StandardButton.Yes
        w.collect.click()
        self.assertTrue(w.current.consent.is_set())
        w.save_btn.click()
        self.assertFalse(Session(root=self.root).consent.is_set())
        w.collect.click()
        self.assertFalse(w.current.consent.is_set())
        w.collect.click()
        w.stop_all()
        self.assertFalse(w.current.consent.is_set())
        self.assertEqual(question.call_count, 3)

    def test_area_entry_and_profile_above_200(self):
        w = self.win
        w.area.setValue(200)
        w.area.stepUp()
        self.assertEqual(w.read()["area"], 201)
        w.area.setValue(1)
        w.area.stepDown()
        self.assertEqual(w.read()["area"], 1)
        w.area.lineEdit().setText("1001")
        w.language_btn.click()
        w.save_btn.click()
        w.close()
        self.win = Window(self.root)
        self.assertEqual(self.win.read()["area"], 1001)

    def test_app_icon(self):
        from PySide6.QtGui import QPixmap

        from desktop import app_icon

        with TemporaryDirectory() as d:
            root = Path(d)
            path = root / "config" / "icon.png"
            path.parent.mkdir()
            original = app_icon(root).pixmap(32, 32).toImage()
            self.assertFalse(original.isNull())
            pic = QPixmap(64, 64)
            pic.fill()
            self.assertTrue(pic.save(str(path)))
            self.assertNotEqual(app_icon(root).pixmap(32, 32).toImage(), original)
            path.write_bytes(b"bad")
            self.assertEqual(app_icon(root).pixmap(32, 32).toImage(), original)

    def test_portable(self):
        w = self.win
        w.area.setValue(198)
        w.runs.setValue(0)
        self.assertFalse(w.read()["dry"])
        w.dry.click()
        w.routes.down.click()
        w.items.add.click()
        w.extra.click()
        w.save_btn.click()
        cfg = json.loads((self.root / "config/settings.json").read_text("utf-8"))
        self.assertEqual(cfg["routes"][0], "event")
        self.assertEqual(len(cfg["items"]), 3)
        self.assertTrue(cfg["extra"])
        self.assertTrue(cfg["dry"])
        self.assertEqual(cfg["runs"], 0)
        self.assertEqual(cfg["area"], 198)
        w.close()
        target = self.root / "copied"
        target.mkdir()
        (self.root / "config").rename(target / "config")
        self.win = Window(target)
        self.assertEqual(self.win.read()["area"], 198)
        self.assertFalse(self.win.read()["dry"])

    @patch("desktop.Device")
    def test_scan(self, device):
        w = self.win
        device.return_value.scan.return_value = ["emulator-5554"]
        w.scan_btn.click()
        deadline = time.monotonic() + 3
        while w.scanning and time.monotonic() < deadline:
            w.poll()
            time.sleep(0.02)
        self.assertEqual(w.read()["serial"], "emulator-5554")

    @patch("desktop.QInputDialog.getText", return_value=("Farm 2", True))
    @patch("app.Device")
    def test_workers(self, device, _):
        w = self.win

        def fake(cfg):
            d = Mock()
            d.connect.return_value = cfg["serial"]
            return d

        device.side_effect = fake
        running = threading.Barrier(3, timeout=8)

        def loop(session, cfg, d):
            session.reserve(d.connect())
            running.wait()
            session.stop.wait(8)

        with patch.object(Session, "loop", loop):
            w.serial.setCurrentText("emulator-5554")
            w.start.click()
            w.new_profile()
            self.assertEqual(w.current.name, "Farm 2")
            self.assertFalse(w.dry.isChecked())
            self.assertEqual(w.serial.currentText(), "")
            w.serial.setCurrentText("emulator-5556")
            w.start.click()
            running.wait()
            self.assertEqual(len(w.slots.owners), 2)
            w.pause.click()
            self.assertTrue(w.sessions[1].pause.is_set())
            self.assertFalse(w.sessions[0].pause.is_set())
            w.profiles.setCurrentIndex(0)
            self.assertEqual(w.serial.currentText(), "emulator-5554")
            w.stop_key.activated.emit()
            for s in w.sessions:
                s.worker.join(timeout=1)
                self.assertFalse(s.active())
            self.assertFalse(w.slots.owners)


if __name__ == "__main__":
    unittest.main()
