"""Smart decisions and unattended recovery, with simulated time and no ADB."""

import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import Mock, patch

import numpy as np

from app import Session
from smart import State
from strategy import DEFAULT, Pilot, validate
from vision import Screen

SMART = DEFAULT | {"smart": True, "dry": False}
HEALTHY = State(90, (2, 15), 240)


def screen():
    s = Mock(size=(1280, 720), details={})
    s.relic_popup.return_value = False
    s.achievements_unlocked.return_value = False
    s.tune_up.return_value = False
    s.auto_dialog.return_value = False
    s.has.return_value = False
    s.maze_exit.return_value = None
    s.event.return_value = None
    s.retry_network.return_value = None
    s.recovery_prompt.return_value = None
    s.native.side_effect = lambda point: point
    s.diagnostic.return_value = {}
    return s


def event(name, captions):
    s = screen()
    s.event.return_value = (910, 420)
    s.details["event_check"] = "option"
    s.event_options.return_value = (
        name,
        {k: (910, 420 + i * 90) for i, k in enumerate(captions)},
    )
    return s


class Decisions(unittest.TestCase):
    def test_old_and_corrupt_profiles(self):
        cfg = {"routes": DEFAULT["routes"][::-1], "area": 70}
        self.assertIsNone(Pilot(cfg).smart)
        with TemporaryDirectory() as folder:
            path = Path(folder) / "config/settings.json"
            path.parent.mkdir()
            for invalid in (
                {"smart_mode": "other"},
                {"smart_hp": 0},
                {"smart_ore": -1},
                {"smart_fallback": "True"},
            ):
                data = SMART | cfg | invalid
                with self.assertRaises(ValueError):
                    validate(data)
                path.write_text(json.dumps(data))
                session = Session(root=folder)
                self.assertFalse(session.cfg["smart"])
                self.assertEqual(session.cfg["area"], 70)
                self.assertEqual(session.cfg["routes"], cfg["routes"])
                self.assertTrue(session.cfg["dry"])

    def test_only_current_routes_and_committed_state(self):
        s = screen()
        s.has.side_effect = lambda *names, **kw: names[0] == "route"
        options = [
            (kind, 460, i * 80 + 100)
            for i, kind in enumerate(("event", "unknown", "risky", "battle", "rest"))
        ]
        s.route.return_value = options, 260
        self.assertEqual(Pilot(DEFAULT).decide(s).value, "unknown")
        s.map_state.assert_not_called()
        s.map_state.return_value = HEALTHY
        for mode, expected in (
            ("balanced", "risky"),
            ("safe", "battle"),
            ("ore", "unknown"),
        ):
            pilot = Pilot(SMART | {"smart_mode": mode})
            a = pilot.decide(s)
            self.assertEqual(a.value, expected)
            self.assertEqual(pilot.smart.current, State())
            pilot.commit(a, s)
            self.assertEqual(
                pilot.smart.current, HEALTHY if a.code == "route" else State()
            )
        for state, expected in (
            (State(), "rest"),
            (State(33, (3, 15), 100), "rest"),
            (State(80, (11, 15), 20), "battle"),
            (State(80, (2, 15), 3000), "battle"),
        ):
            s.map_state.return_value = state
            self.assertEqual(pilot.decide(s).value, expected)
        s.route.return_value = [("boss", 460, 260)], 260
        self.assertEqual(pilot.decide(s).value, "boss")
        s.route.return_value = [], 260
        self.assertEqual(pilot.decide(s).code, "wait")

    def test_unreadable_map(self):
        s = Screen(np.zeros((720, 1280, 3), np.uint8), Mock())
        s.ocr.read.return_value = "3/0"
        self.assertEqual(s.map_state(), State())

    def test_event_order_and_no_double_tap(self):
        p = Pilot(SMART)
        s = event("acid", ("escape", "take ore"))
        self.assertEqual(p.decide(s).point, (910, 420))
        p.smart.current = HEALTHY
        a = p.decide(s)
        self.assertEqual(a.point, (910, 510))
        p.commit(a, s)
        self.assertEqual(p.decide(s, 300).code, "wait")
        s.details["event_check"] = "next"
        s.same_panel.return_value = False
        s.event.return_value = (1150, 670)
        self.assertEqual(p.decide(s).value, "next")

    def test_unknown_options(self):
        p = Pilot(SMART)
        s = event("unknown", ("drink", "leave"))
        self.assertEqual(p.decide(s).point, (910, 510))
        self.assertEqual(Pilot(SMART | {"recover": False}).decide(s).code, "wait")
        self.assertEqual(p.decide(event("unknown", ("enter", "go"))).code, "wait")
        f = Pilot(SMART | {"smart_fallback": True})
        for labels in (
            ("pay ore", "go"),
            ("leave maze", "stay"),
            ("leave maze", "give up", "trade"),
            ("give", "decline"),
            ("enter", ""),
            ("buy", "cancel"),
        ):
            self.assertEqual(f.decide(event("new", labels)).code, "wait")
        self.assertEqual(f.decide(event("unknown", ("enter", "go"))).point, (910, 420))
        s = event("unknown", ("enter", "go"))
        s.details["event_check"] = "button"
        self.assertEqual(f.decide(s).code, "wait")

    def test_known_rules(self):
        for mode, expected in (
            ("safe", ("escape", "leave", "leave")),
            ("balanced", ("take ore", "leave", "drink")),
            ("ore", ("take ore", "risk it", "drink")),
        ):
            policy = Pilot(SMART | {"smart_mode": mode}).smart
            policy.current = HEALTHY
            self.assertEqual(
                tuple(policy.event(k) for k in ("acid", "wings", "big fish")), expected
            )

    def test_relic_effect_and_ore_cost(self):
        p = Pilot(SMART).smart
        cards = [
            ("Cost", "Lose 10 Ore"),
            ("Speed", "more Speed"),
            ("Collector", "Collect 25% more Tatsumiya Ore"),
        ]
        tags = ["ore", "speed", "ore"]
        self.assertEqual(p.relic(cards, tags), (1, "speed"))
        p.current = HEALTHY
        self.assertEqual(p.relic(cards, tags), (2, "ore"))
        self.assertIsNone(p.relic(cards[:1], tags[:1]))

    def test_result_after_overlay_requires_complete_screen(self):
        p = Pilot(SMART)
        p.reward_closed = True
        s = screen()
        s.has.side_effect = lambda *n, **kw: n == ("results", "oreLabel", "resultsNext")
        self.assertEqual(p.decide(s, 1).code, "wait")
        self.assertEqual(p.decide(s, 8).code, "results")
        s.details["relic_check"] = "pending"
        self.assertEqual(p.decide(s, 30).code, "wait")


class Overnight(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.session = Session(root=folder.name)
        self.device = Mock()
        self.device.connect.return_value = "emulator-5554"
        self.device.package.return_value = "test.game"
        self.elapsed = 0
        self.delays = []
        self.blank = screen()

    def play(self, cfg, frames, limit=175):
        def wait(delay):
            self.delays.append(delay)
            self.elapsed += delay
            return self.elapsed > limit or self.session.stop.is_set()

        self.session.stop.wait = wait
        with (
            patch("app.Reader"),
            patch("app.Screen", side_effect=frames),
            patch("app.time.monotonic", side_effect=lambda: self.elapsed),
        ):
            self.session.loop(cfg, self.device)

    def test_watch_then_resume_only_consistent_frames(self):
        seen = []

        def frames(*_):
            if self.elapsed < 130:
                return self.blank
            seen.append(self.elapsed)
            return event("new", ("enter" if len(seen) == 1 else "go", "stay"))

        self.device.input.side_effect = lambda _: self.session.stop.set()
        self.play(SMART | {"smart_fallback": True}, frames)
        self.assertEqual(len(seen), 3)
        self.device.input.assert_called_once_with((910, 420))
        self.assertIn(2, self.delays)
        self.assertIn(5, self.delays)
        self.assertTrue(any("đã nhận diện lại" in line for line in self.session.logs))

    def test_eight_hours_recover_without_classic_fallback(self):
        def frames(*_):
            if self.elapsed < 8 * 3600:
                return self.blank
            return event("new", ("?", "leave"))

        self.device.input.side_effect = lambda _: self.session.stop.set()
        self.play(SMART, frames, limit=8 * 3600 + 10)
        self.assertGreaterEqual(self.elapsed, 8 * 3600)
        self.assertEqual(self.session.stats["misses"], 1)
        self.device.input.assert_called_once_with((910, 510))

    def test_static_screen_no_input_or_relaunch(self):
        self.play(SMART, lambda *_: self.blank)
        self.assertEqual(self.session.stats["state"], "Đang theo dõi")
        self.device.input.assert_not_called()
        self.device.launch.assert_not_called()
        self.assertFalse((self.session.root / "dataset").exists())

    def test_classic_and_recovery_off_keep_timeout(self):
        for override in ({"smart": False}, {"recover": False}):
            self.elapsed = 0
            with self.assertRaisesRegex(RuntimeError, "100"):
                self.play(SMART | override, lambda *_: self.blank)
        self.device.input.assert_not_called()

    def test_wrong_foreground_after_idle(self):
        self.device.package.side_effect = lambda: (
            "test.game" if self.elapsed < 130 else "test.other"
        )

        def frames(*_):
            if self.device.input.called and self.elapsed < 130:
                return self.blank
            s = screen()
            s.has.side_effect = lambda *names, **kw: names[0] == "report"
            return s

        with self.assertRaisesRegex(RuntimeError, "Android"):
            self.play(SMART, frames)
        self.device.input.assert_called_once()
