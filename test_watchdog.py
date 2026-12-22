"""Simulated stalls, retries and UI changes. Never touches a real device."""

import unittest
from unittest.mock import Mock, patch

import cv2 as cv
import numpy as np

import test_smart as sim
from strategy import Action, Pilot
from test_pilot import reward_overlay
from vision import Screen
from watchdog import Watchdog

NIGHT = sim.SMART | {"smart_overnight": True, "serial": "emulator-5554"}


def report():
    s = sim.screen()
    s.has.side_effect = lambda *names, **kw: names[0] == "report"
    return s


class GuardTests(unittest.TestCase):
    def test_exit_fallback_requires_both_labels_and_layout(self):
        frame = np.zeros((720, 1280, 3), np.uint8)
        frame[145:465, 330:1226] = 235
        frame[490:540, 35:280] = 235
        frame[650:689, 876:1035] = 235
        frame[645:694, 1049:1252] = 235
        reader = Mock()
        for labels, expected in (
            (["Leave", "Status"], ("shop", (1150, 670))),
            (["Purchase"], None),
            (["Leave", "Confirm"], None),
            (["Leave Maze"], None),
        ):
            reader.read.side_effect = labels
            self.assertEqual(Screen(frame, reader).maze_exit(), expected)
        reader.read.side_effect = AssertionError("Unexpected OCR")
        for changed in (frame // 2, np.roll(frame, 40, axis=1)):
            self.assertIsNone(Screen(changed, reader).maze_exit())
        frame[145:465] = 0
        self.assertIsNone(Screen(frame, reader).maze_exit())

    def test_moved_shop_requires_both_labels(self):
        frame = np.zeros((720, 1280, 3), np.uint8)
        frame[145:465, 330:1226] = 235
        frame[490:540, 35:280] = 235
        frame[650:689, 876:1035] = 235
        frame[645:694, 1049:1252] = 235
        frame = np.roll(frame, -60, axis=0)
        for label, expected in [("Status", ("shop", (1150, 610))), ("Purchase", None)]:
            reader = Mock()
            reader.read.side_effect = ["Leave", label]
            s = Screen(frame, reader)
            self.assertIsNone(s.maze_exit())
            self.assertEqual(s.maze_exit(rescue=True), expected)

    def test_long_cycle_and_distinct_tune_targets(self):
        w = Watchdog()
        for i in range(18):
            a = Action(f"stage{i % 9}", "", (10, 10))
            self.assertTrue(w.allows(a, i))
            w.sent(a, i, None)
        self.assertFalse(w.allows(Action("stage0", "", (10, 10)), 19))
        for key in ("000", "100", "001", "101", "002", "102", "003", "103"):
            a = Action("section", "", (80, 230 if key[0] == "0" else 317), key)
            self.assertTrue(w.allows(a, 20))
            w.sent(a, 20, None)

    def test_cycle_ignores_text_and_animation(self):
        w = Watchdog()
        for i, kind in enumerate(("quest", "maze", "quest", "maze", "quest")):
            a = Action(kind, str(i), (300 + i, 400))
            self.assertEqual(w.allows(a, i), i < 4)
            if i < 4:
                w.sent(a, i, None)
        w.advance(Action("route", ""), {"smart_state": (30, (2, 15), 50)}, False)
        self.assertTrue(w.allows(a, 9))
        w.sent(a, 9, None)
        for step in (2, 1):
            w.advance(
                Action("route", ""), {"smart_state": (90, (step, 15), 250)}, False
            )
            self.assertFalse(w.allows(a, 100))
        w.advance(Action("route", ""), {"smart_state": (90, (3, 15), 250)}, False)
        self.assertTrue(w.allows(a, 101))

    def test_safe_override_keeps_profile(self):
        cfg = NIGHT | {"smart_mode": "ore"}
        self.assertEqual(Pilot(cfg).smart.mode, "safe")
        self.assertEqual(Pilot(cfg | {"smart_overnight": False}).smart.mode, "ore")

    def test_unknown_result_and_danger_words(self):
        reader = Mock()
        for title, expected in (
            ("OTHER RESULT", ("outside", (300, 550))),
            ("BUY ITEM", None),
            ("PAY 300 ORE", None),
            ("CHOOSE", None),
        ):
            s = Screen(reward_overlay(), reader)
            reader.read.return_value = title
            self.assertFalse(s.relic_popup())
            self.assertEqual(s.recovery_prompt(), expected)
        frame = reward_overlay()
        frame[560:614, 460:785] = (145, 45, 245)
        s = Screen(frame, reader)
        reader.read.return_value = "OTHER RESULT"
        self.assertFalse(s.relic_popup())
        self.assertIsNone(s.recovery_prompt())

    def test_next_budget(self):
        g = Watchdog()
        s = Mock()
        s.details = dict(event_pink=0.8, event_next=0.94)
        s.same_panel.return_value = True
        a = Action("event", "", (1153, 667), "next")
        g.sent(a, 0, s)
        self.assertFalse(g.allows(a, 14, s, True))
        self.assertFalse(g.allows(a, 16, s, False))
        self.assertTrue(g.allows(a, 16, s, True))
        s.details["event_pink"] = 0.4
        self.assertFalse(g.allows(a, 17, s, True))
        s.details["event_pink"] = 0.8
        g.sent(a, 18, s)
        self.assertFalse(g.allows(a, 99, s, True))

    def test_shifted_popup(self):
        frame = np.zeros((720, 1280, 3), np.uint8)
        frame[160:600, 330:1010] = 230
        cv.putText(frame, "Close", (630, 495), cv.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 0), 2)
        reader = Mock()
        reader.read.side_effect = ["Bonus received Close", "Close"]
        self.assertEqual(Screen(frame, reader).recovery_prompt()[0], "close")
        reader.read.side_effect = ["Buy rewards Close"]
        self.assertIsNone(Screen(frame, reader).recovery_prompt())

    def test_one_information_button(self):
        frame = np.zeros((720, 1280, 3), np.uint8)
        frame[180:580, 300:980] = 230
        cv.putText(frame, "Close", (600, 545), cv.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 0), 2)
        for text, kind in (
            ("Rewards obtained Close", "close"),
            ("Buy rewards Close", None),
            ("Login required Close", "account"),
            ("Rewards Close Cancel", None),
        ):
            reader = Mock()
            reader.read.side_effect = [text, "Close"]
            prompt = Screen(frame, reader).recovery_prompt()
            self.assertEqual(prompt and prompt[0], kind)
        reader = Mock()
        reader.read.side_effect = ["Rewards obtained Close", "", "Close"]
        self.assertEqual(Screen(frame, reader).recovery_prompt()[0], "close")
        frame[512:557, 321:420] = 20
        reader = Mock()
        reader.read.side_effect = ["Rewards obtained Close", "Close"]
        self.assertIsNone(Screen(frame, reader).recovery_prompt())


class Recovery(unittest.TestCase):
    setUp = sim.Overnight.setUp
    play = sim.Overnight.play

    @staticmethod
    def exit_screen(panel, sample=1):
        s = sim.screen()
        s.maze_exit.return_value = (panel, (1150, 670))
        s.panel_sample.return_value = sample
        s.same_panel.side_effect = lambda previous, **kw: previous == sample
        return s

    def test_frozen_exit_retries_once_then_waits(self):
        times = []
        self.device.input.side_effect = lambda _: times.append(self.elapsed)
        shop = self.exit_screen("shop")
        self.play(NIGHT, lambda *_: shop)
        self.assertEqual(len(times), 2)
        self.assertGreaterEqual(times[1] - times[0], 4)
        self.assertEqual(self.session.stats["recoveries"], 1)
        self.assertEqual(self.session.stats["state"], "Đang theo dõi")

    def test_exit_retry_requires_recovery(self):
        shop = self.exit_screen("shop")
        self.play(NIGHT | {"recover": False}, lambda *_: shop, limit=20)
        self.device.input.assert_called_once_with((1150, 670))

    def test_changed_content_does_not_unlock_same_exit(self):
        shops = [self.exit_screen("shop", i) for i in (1, 2)]
        self.play(NIGHT, lambda *_: shops[int(self.device.input.called)])
        self.device.input.assert_called_once()

    def test_exit_needs_consecutive_matching_panels(self):
        a, b = (self.exit_screen("shop", i) for i in (1, 2))
        self.play(NIGHT, lambda *_: (a, b)[self.device.snap.call_count % 2], limit=6)
        self.device.input.assert_not_called()

    def test_exit_cycle_does_not_restart(self):
        screens = [self.exit_screen(k) for k in ("support", "shop")]
        self.play(NIGHT, lambda *_: screens[self.device.input.call_count % 2])
        self.assertEqual(self.device.input.call_count, 2)

    def test_classic_slow_transition(self):
        for code in ("done", "battle_end", "route", "buff"):
            self.setUp()
            self.blank.same_panel.return_value = True

            def decide(p, s, age, code=code):
                if self.elapsed > 22:
                    return Action("quest", "", (9, 9))
                return Action(code, code, (1, 2), 0)

            with patch("app.Pilot.decide", decide):
                self.play(sim.SMART | {"smart": False}, lambda *_: self.blank, limit=24)
            taps = [c.args[0] for c in self.device.input.call_args_list]
            self.assertLessEqual(taps.count((1, 2)), 3)
            self.assertIn((9, 9), taps)

    def test_classic_first_recovered_row(self):
        s = sim.screen()
        s.details["event_check"] = "button"
        s.event_options.return_value = (
            "acid",
            {"escape": (910, 530), "take ore": (910, 450)},
        )
        p = Pilot({"smart": False})
        self.assertEqual(p.decide(s, 2).code, "wait")
        self.assertEqual(p.decide(s, 6).point, (910, 450))

    def test_same_action_frozen(self):
        s = report()
        self.play(NIGHT, lambda *_: s)
        self.device.input.assert_called_once()
        self.assertEqual(self.session.stats["state"], "Đang theo dõi")

    def test_loop_then_real_progress(self):
        def decide(p, s, age):
            if self.elapsed > 120:
                return Action("battle_end", "", (11, 16))
            name = ("quest", "maze")[self.device.input.call_count % 2]
            return Action(name, "", (10, 12))

        with patch("app.Pilot.decide", decide):
            self.play(NIGHT, lambda *_: self.blank)
        self.assertEqual(
            [c.args[0] for c in self.device.input.call_args_list],
            [(10, 12)] * 4 + [(11, 16)],
        )

    def test_recovery_needs_game_and_same_overlay(self):
        notice = sim.screen()
        notice.recovery_prompt.return_value = "outside", (300, 550)
        notice.close_point = (1237, 42)
        notice.same_panel.return_value = True

        def frames(*_):
            if not self.device.input.called:
                return report()
            return notice

        self.play(NIGHT, frames)
        self.assertEqual(
            [c.args[0] for c in self.device.input.call_args_list],
            [(1150, 673), (300, 550), (1237, 42)],
        )
        self.assertEqual(self.session.stats["recoveries"], 2)

    def test_changed_overlay_no_cross(self):
        notice = sim.screen()
        notice.recovery_prompt.return_value = "outside", (300, 550)
        notice.same_panel.side_effect = lambda *args, **kw: (
            self.device.input.call_count < 2
        )
        self.play(NIGHT, lambda *_: notice if self.device.input.called else report())
        self.assertEqual(self.device.input.call_count, 2)

    def test_no_unanchored_notice_or_dry_input(self):
        self.blank.recovery_prompt.return_value = "outside", (300, 550)
        self.play(NIGHT, lambda *_: self.blank)
        self.elapsed = 0
        self.play(NIGHT | {"dry": True}, lambda *_: report(), limit=10)
        self.device.input.assert_not_called()
        self.device.launch.assert_not_called()

    def test_network_retry_has_cooldown(self):
        taps = []
        self.device.input.side_effect = lambda p: taps.append(self.elapsed)
        s = sim.screen()
        s.retry_network.return_value = (640, 546)
        self.play(NIGHT, lambda *_: s, limit=690)
        self.assertEqual(len(taps), 5)
        for a, b, seconds in zip(taps, taps[1:], (10, 60, 300, 300)):
            self.assertGreaterEqual(b - a, seconds)

    def test_long_disconnect_resumes_same_serial(self):
        self.device.snap.side_effect = [ConnectionError("offline")] * 7 + [1, 1, 1]
        self.device.input.side_effect = lambda _: self.session.stop.set()
        self.play(NIGHT, lambda *_: report(), limit=300)
        self.assertIn(60, self.delays)
        self.device.input.assert_called_once()
        self.assertGreater(self.elapsed, 100)

    def test_cannot_switch_device(self):
        self.device.connect.side_effect = ["emulator-5554", "emulator-5556"]
        self.device.snap.side_effect = ConnectionError("offline")
        with self.assertRaisesRegex(RuntimeError, "ADB"):
            self.play(NIGHT, lambda *_: report())
        self.device.input.assert_not_called()

    def test_no_retry_on_uncertain_buy(self):
        self.device.input.side_effect = ConnectionError("offline")
        with (
            patch(
                "app.Pilot.decide",
                return_value=Action("buy", "", (300, 400), ("202", 100)),
            ),
            self.assertRaisesRegex(RuntimeError, "số dư"),
        ):
            self.play(NIGHT, lambda *_: self.blank)
        self.device.input.assert_called_once()

    def test_crash_relaunch_uses_bound_package_only(self):
        self.device.package.side_effect = lambda: (
            "test.game"
            if not self.device.input.called or self.device.launch.called
            else "com.ldplayer.launcher"
        )
        self.play(
            NIGHT, lambda *_: self.blank if self.device.input.called else report()
        )
        self.device.launch.assert_called_once_with("test.game")
        self.device.input.assert_called_once()

    def test_account_blocks_recovery(self):
        self.blank.recovery_prompt.return_value = "account", ()
        with self.assertRaisesRegex(RuntimeError, "tài khoản"):
            self.play(
                NIGHT, lambda *_: self.blank if self.device.input.called else report()
            )
        self.device.input.assert_called_once()
