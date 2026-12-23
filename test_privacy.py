"""Offline opt-in, file boundary, timing and SKIP regression tests."""

import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import Mock, patch
from zipfile import ZipFile

import cv2 as cv
import numpy as np

from app import Session
from dataset import Dataset, category
from metrics import Metrics, recent_runs
from strategy import DEFAULT, Action, Pilot, next_delay, validate


class Privacy(unittest.TestCase):
    def setUp(self):
        self.tmp = TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.s = Session(root=self.root)
        self.store = self.s.dataset
        self.image = np.zeros((720, 1280, 3), np.uint8)
        self.device = Mock()
        self.device.package.return_value = "test.game"

    def save(self, age=0, kind="boss", settings=DEFAULT):
        return self.store.save(kind, self.image, age, settings, self.s.consent)

    def test_no_consent_from_disk(self):
        self.s.pref.parent.mkdir()
        self.s.pref.write_text(
            json.dumps({"consent": True, "collect": True, "sample_all": True}), "utf-8"
        )
        self.s = Session(root=self.root)
        self.assertFalse(self.s.consent.is_set())
        self.assertNotIn("collect", self.s.cfg)
        self.assertIsNone(self.save())
        self.s.sample("boss", self.image, 0, self.device, "test.game", DEFAULT)
        self.device.package.assert_not_called()
        self.assertFalse(self.store.path.parent.exists())

    def test_gate(self):
        self.s.consent.set()
        for pkg in ("", "other.app"):
            self.s.sample("unknown", self.image, 0, self.device, pkg, DEFAULT)
        self.assertFalse(self.store.path.exists())
        self.s.sample("unknown", self.image, 0, self.device, "test.game", DEFAULT)
        self.assertEqual(self.s.stats["saved"], 1)
        self.s.consent.clear()
        self.assertIsNone(self.save(5))
        self.s.consent.set()
        self.s.pause.set()
        self.s.sample("boss", self.image, 6, self.device, "test.game", DEFAULT)
        self.assertEqual(self.store.usage()[0], 1)

    def test_only_selected_categories(self):
        action = Action("battle", "")
        self.assertIsNone(category(action, False, DEFAULT))
        self.assertEqual(category(action, True, DEFAULT), "boss")
        self.assertEqual(
            category(action, True, DEFAULT, outcome="unconfirmed"), "skip_failed"
        )
        self.assertEqual(
            category(Action("wait", ""), False, DEFAULT, stuck=True), "unknown"
        )
        opts = dict(DEFAULT, sample_all=True)
        self.assertIsNone(category(action, True, dict(opts, sample_boss=False)))
        self.assertIsNone(
            category(
                action, False, dict(opts, sample_failed=False), outcome="unconfirmed"
            )
        )
        for code in ("quest", "login", "maze", "wait"):
            self.assertIsNone(category(Action(code, ""), False, opts))
        for code, label in (
            ("route", "routes"),
            ("buff", "relics"),
            ("event", "events"),
            ("max", "tune_up"),
            ("skip", "battle"),
        ):
            self.assertEqual(category(Action(code, ""), False, opts), label)

    def test_session_end(self):
        self.s.consent.set()
        with patch("app.Device"), patch.object(self.s, "loop"):
            self.s.run(DEFAULT)
        self.assertFalse(self.s.consent.is_set())

    def test_capacity(self):
        for n in [0, 5001]:
            with self.assertRaises(ValueError):
                validate({"limit_mb": n})
        self.s.consent.set()
        random_image = np.random.default_rng(1234).integers(
            0, 256, self.image.shape, dtype=np.uint8
        )
        self.s.sample(
            "battle",
            random_image,
            4,
            self.device,
            "test.game",
            dict(DEFAULT, limit_mb=1),
        )
        self.assertTrue(self.store.full)
        self.assertFalse(self.s.consent.is_set())
        self.assertEqual(self.store.usage(), (0, 0))

    def test_dedup_and_cooldown(self):
        self.s.consent.set()
        self.assertEqual(self.save(), "saved")
        self.image[:] = 1
        self.assertIsNone(self.save(3))
        self.image[:] = 36
        self.assertIsNone(self.save(4))
        self.assertEqual(self.save(6), "saved")
        self.store = Dataset(self.root, "settings")
        self.assertIsNone(self.save(100))
        self.assertEqual(self.store.usage()[0], 2)

    def test_local_export_is_png_only(self):
        self.s.consent.set()
        self.save()
        folder = self.store.path / "boss"
        for filename in ("session.log", "settings.json", "UID.png", "a" * 64 + ".png"):
            (folder / filename).write_bytes(b"private")
        self.s.save(DEFAULT)
        other = Dataset(self.root, "player-abcde123")
        other.save("events", self.image, 3, DEFAULT, self.s.consent)
        archive = self.root / "out.zip"
        self.assertEqual(self.store.export(archive), 1)
        with ZipFile(archive) as z:
            self.assertEqual(z.namelist(), ["boss/00001.png"])
            self.assertEqual(z.infolist()[0].date_time[0], 1980)
            png = z.read(z.namelist()[0])
            self.assertTrue(
                np.array_equal(cv.imdecode(np.frombuffer(png, np.uint8), 1), self.image)
            )
        with self.assertRaises(FileExistsError):
            self.store.export(archive)
        with self.assertRaises(ValueError):
            self.store.export(self.root / "fake.txt")
        with self.assertRaises(ValueError):
            Dataset(self.root, "../test")

    def test_junction_blocked(self):
        self.s.consent.set()
        # Model a Windows directory junction without requiring special privileges.
        with patch.object(
            type(self.store.path),
            "is_junction",
            new=lambda path: path == self.store.path.parent,
            create=True,
        ):
            with self.assertRaises(OSError):
                self.save()
            with self.assertRaises(OSError):
                self.store.export(self.root / "refused.zip")
        self.assertFalse(self.store.path.exists())
        self.assertFalse((self.root / "refused.zip").exists())

    def test_redirected_category(self):
        self.s.consent.set()
        self.store.path.mkdir(parents=True)
        elsewhere = self.root / "external"
        elsewhere.mkdir()
        redirect = self.store.path / "boss"
        try:
            redirect.symlink_to(elsewhere, target_is_directory=True)
        except OSError:
            self.skipTest("Directory symlinks unavailable")
        # Some Wine versions report success without creating a link.
        if not redirect.exists() and not redirect.is_symlink():
            self.skipTest("No directory link created by OS")
        with self.assertRaises(OSError):
            self.save()
        self.assertFalse(list(elsewhere.iterdir()))
        with self.assertRaises(ValueError):
            self.store.export(self.root / "out.zip")


class Timing(unittest.TestCase):
    @patch("strategy.time.monotonic")
    def test_boss_retries(self, clock):
        p = Pilot(DEFAULT)
        p.commit(Action("route", "", value="boss"))
        screen = Mock()
        screen.has.return_value = True
        screen.relic_popup.return_value = False
        screen.details = {}
        screen.can_skip.return_value = True
        self.assertTrue(p.boss)
        for attempt in range(1, 4):
            clock.return_value = attempt * 1.5
            a = p.decide(screen)
            self.assertEqual((a.code, a.value), ("skip", attempt))
            p.commit(a)
            clock.return_value += 1.499
            self.assertEqual(p.decide(screen).code, "battle")
        clock.return_value = 22
        self.assertEqual(p.decide(screen).code, "battle")
        p.commit(Action("battle_end", ""))
        self.assertFalse(p.boss)
        screen.can_skip.return_value = False
        self.assertEqual(p.decide(screen).code, "battle")
        screen.can_skip.return_value = True
        self.assertEqual(p.decide(screen).value, 1)

    def test_adaptive(self):
        for mode in ("balanced", "performance"):
            a = Action("route", "")
            self.assertLess(next_delay(mode, a, 0.15), next_delay(mode, a))
            self.assertGreaterEqual(next_delay(mode, a, 1), 0.75 * next_delay(mode, a))
        for code in ("buy", "prepare", "skip", "done", "retry"):
            a = Action(code, "")
            self.assertEqual(
                next_delay("performance", a, 1), next_delay("performance", a)
            )

    def test_delays(self):
        for code in ("pick", "buy", "skip", "route", "start", "done", "buff"):
            a = Action(code, "", delay=1.8)
            self.assertLess(next_delay("performance", a), next_delay("balanced", a))
            self.assertLess(next_delay("balanced", a), next_delay("eco", a))
        for code in ("scroll", "login", "retry"):
            self.assertEqual(next_delay("performance", Action(code, "", delay=3)), 3)

    def test_stats(self):
        p = Pilot(DEFAULT)
        m = Metrics()
        m.record(p, Action("start", ""), 6)
        for tap in (10, 12, 23):
            m.record(p, Action("skip", ""), tap)
            p.last_skip = tap
            if tap == 12:
                self.assertEqual(m.record(p, Action("battle_end", ""), 16), "quick")
        self.assertEqual(m.record(p, Action("battle_end", ""), 35), "unconfirmed")
        m.record(p, Action("results", "", value=125), 40)
        m.record(p, Action("done", ""), 60, balance=80)
        m.record(p, Action("complete", ""), 66)
        snap = m.snapshot()
        self.assertEqual(
            (snap["quick"], snap["skip_battles"], snap["skip_attempts"]), (1, 2, 3)
        )
        self.assertEqual(snap["average"], 60)
        self.assertEqual(snap["runs_hour"], 60)
        self.assertEqual(snap["ore_hour"], 4800)
        m.record(p, Action("start", ""), 75)
        m.record(p, Action("complete", ""), 115)
        self.assertEqual(m.snapshot()["average"], 50)
        self.assertEqual(m.snapshot()["last_run"], 40)
        self.assertEqual(m.snapshot()["ore_min"], 80)
        self.assertEqual(m.snapshot()["measured"], 1)


class RunHistory(unittest.TestCase):
    def test_history_upgrade_strategy(self):
        from metrics import EXTRA_FIELDS, append_run

        p = Pilot(DEFAULT)
        m = Metrics()
        m.record(p, Action("start", ""), 1)
        m.record(p, Action("route", "", value="boss"), 2)
        m.record(p, Action("buff", "", value="atk"), 3)
        with TemporaryDirectory() as d:
            path = Path(d) / "runs.csv"
            append_run(
                path, {k: v for k, v in m.active.items() if k not in EXTRA_FIELDS}
            )
            append_run(path, m.active)
            new, old = recent_runs(path)
            self.assertEqual(
                (new["routes"], new["relics"], new["strategy"]),
                ("boss", "atk", "classic"),
            )
            self.assertEqual(old["routes"], "")

    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.s = Session(root=self.root)

    def test_history_balances_and_coverage(self):
        p = Pilot(DEFAULT)
        m = Metrics(self.s.save_run)
        m.record(p, Action("close_auto", ""), 1)
        m.record(p, Action("start", ""), 2)
        m.observe(5, "wait")
        m.observe(9, "paused")
        m.observe(11, None)
        m.record(p, Action("relic_obtained", ""), 16, method="spacing")
        m.record(p, Action("results", "", value=200), 25)
        m.confirm_balance(30, 150)
        m.record(p, Action("section", ""), 32, balance=150)
        m.record(p, Action("buy", ""), 40, balance=150)
        p.last_purchase = 150
        m.record(p, Action("done", ""), 50, balance=5)
        p.last_purchase = None
        m.record(p, Action("complete", ""), 62)
        m.record(p, Action("start", ""), 67)
        m.record(p, Action("done", ""), 90, balance=0)
        m.record(p, Action("complete", ""), 97)
        m.record(p, Action("start", ""), 100)
        m.record(p, Action("results", "", value=333), 110)
        m.record(p, Action("complete", ""), 120)
        m.record(p, Action("start", ""), 121)
        m.record(p, Action("max", ""), 134, balance=777)
        m.finish(140, "stopped")
        m.finish(150, "error")
        path = self.s.logs_dir / "runs.csv"
        stop, missing, zero, first = recent_runs(path)
        self.assertEqual(
            [
                stop["status"],
                stop["ore_min"],
                missing["settled_ore"],
                zero["settled_ore"],
            ],
            ["stopped", "", "", "0"],
        )
        self.assertEqual(
            [
                first[k]
                for k in (
                    "settled_ore",
                    "results_ore",
                    "last_balance",
                    "first_buy_s",
                    "wait_s",
                    "paused_s",
                    "recoveries",
                    "fallback_reads",
                    "purchases",
                )
            ],
            ["150", "200", "5", "10", "4", "2", "1", "1", "1"],
        )
        self.assertEqual(m.snapshot()["ore_min"], 100)
        self.assertEqual((m.measured, m.timed, m.completed), (2, 4, 3))
        self.assertEqual(len(recent_runs(path, limit=2)), 2)
        other = Session("player-abcdef01", root=self.root)
        self.assertEqual(recent_runs(other.logs_dir / "runs.csv"), [])
        self.assertNotIn("LDPlayer", path.read_text("utf-8-sig"))
        self.assertNotIn("\ufeff", path.read_text("utf-8-sig"))

    def test_clear_record(self):
        p = Pilot(dict(DEFAULT, area=100))
        self.s.load_maxed("A")
        p.maxed["100"] = [11, 1]
        self.s.update_area_record(p, "clear")  # resumed
        self.assertTrue(p.maxed)
        p.started_here = True
        for result in ("unknown", "defeat"):
            self.s.update_area_record(p, result)
            self.assertTrue(p.maxed)
        self.s.update_area_record(p, "clear")
        self.assertFalse(p.maxed)
        self.s.load_maxed("A")
        self.assertEqual(self.s.highest_cleared_area, 100)
        p.maxed["100"] = [11, 1]
        for area in (100, 70, 110):
            p.cfg["area"] = area
            self.s.update_area_record(p, "clear")
            self.assertEqual(bool(p.maxed), area <= 100)
        self.s.load_maxed("B")
        self.assertEqual(self.s.highest_cleared_area, 0)

    def test_cache_boundaries(self):
        p = Pilot(DEFAULT)
        self.assertEqual(self.s.load_maxed("A"), {})
        for key in ("100", "202", "020"):
            p.commit(Action("skip_item", "LvMAX · test", value=key))
        p.commit(Action("skip_item", "disabled", value="101"))
        p.commit(Action("complete", ""))
        self.s.save_maxed(p)
        self.assertEqual(set(self.s.load_maxed("A")), {"100", "202"})
        self.assertEqual(self.s.load_maxed("B"), {})
        self.assertEqual(Session("player-abcdef01", root=self.root).load_maxed("A"), {})
        scene = Mock()
        scene.ore.return_value = 50
        self.assertEqual(p.tune(scene).code, "done")
        scene.tab.assert_not_called()
        for _ in range(10):
            p.commit(Action("complete", ""))
        self.assertEqual(set(p.maxed), {"100", "202"})
        for entry in p.maxed.values():
            entry[1] = 0
        p.commit(Action("complete", ""))
        self.assertEqual(p.maxed, {})

    def test_previous_history(self):
        self.s.save_run({"status": "complete"})
        self.s.save_run({"status": "complete", "result": "clear"})
        self.assertEqual(
            [r["result"] for r in recent_runs(self.s.logs_dir / "runs.csv")],
            ["clear", "unknown"],
        )

    def test_capacity_alerts(self):
        for usage in (79, 80, 90, 95, 96):
            self.s.dataset.used = usage * 1024**2
            self.s.check_capacity({"limit_mb": 100})
        self.assertEqual(self.s.capacity_alert, 95)
        self.assertEqual(sum("Data Collection ≥" in line for line in self.s.logs), 2)

    def test_history_missing_and_invalid_file(self):
        p = Pilot(DEFAULT)
        m = Metrics(self.s.save_run)
        m.record(p, Action("complete", ""), 2)
        self.assertEqual(m.timed, 0)
        m.record(p, Action("start", ""), 5)
        m.finish(15, "error")
        self.assertIsNone(m.snapshot()["ore_min"])
        path = self.s.logs_dir / "runs.csv"
        self.assertEqual(recent_runs(path)[0]["status"], "error")
        path.write_text("other,data", "utf-8")
        with patch.object(self.s, "log") as log:
            self.s.save_run({"version": "0.6"})
            log.assert_called_once()
        self.assertEqual(path.read_text("utf-8"), "other,data")
