import os
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

import cv2
import numpy as np

from app import Session
from device import Device
from strategy import DEFAULT, ITEMS, Action, Pilot, classify, validate
from vision import Reader, Screen


class Policy(unittest.TestCase):
    def test_limits(self):
        for v in (1, 200):
            self.assertEqual(validate({"area": v})["area"], v)
        for bad in (
            {"area": 0},
            {"area": 201},
            {"items": ["xyz"]},
            {"buffs": ["ore"]},
            {"runs": -1},
        ):
            with self.assertRaises(ValueError):
                validate(bad)

    def test_relic(self):
        self.assertEqual(classify("Tatsumiya Core", ""), "ore")
        self.assertEqual(classify("Boost Gear", ""), "speed")
        self.assertEqual(classify("Power Force", ""), "atk")
        self.assertIsNone(classify("Worm", "Enemies ATK decreases"))
        self.assertIsNone(classify("Dodge", "Decreases all enemies' SPD"))
        self.assertIsNone(classify("Armor Gear", ""))

    def test_ore(self):
        s = Mock()
        s.ore.return_value = 65
        s.score.return_value = 1
        s.tab.return_value = 2
        s.item_state.return_value = ("LvMAX", None)
        p = Pilot(DEFAULT)
        self.assertEqual(p.tune(s).code, "skip_item")
        p.commit(p.tune(s))
        self.assertEqual(p.tune(s).code, "section")
        p.skipped.update(p.queue)
        self.assertEqual(p.tune(s).code, "done")
        p = Pilot(dict(DEFAULT, extra=True))
        self.assertEqual(len(p.queue), len(ITEMS))
        p.skipped.update(DEFAULT["items"])
        self.assertNotEqual(p.tune(s).code, "done")
        p.commit(Action("buy", "", value=("100", 65)))
        self.assertEqual(p.tune(s).code, "blocked")

    def test_upgrade_settings(self):
        cfg = validate({"area": 50, "items": ["202", "200", "201", "100", "101"]})
        self.assertTrue(cfg["skip"])
        self.assertEqual(cfg["performance"], "balanced")
        with self.assertRaises(ValueError):
            validate({"performance": "unlimited"})

    def test_tune_order_and_balance(self):
        p = Pilot({"items": ["202", "200", "201", "100", "101"]})
        s = Mock()
        s.ore.return_value = 160
        s.multiplier_ready.return_value = False
        self.assertEqual(p.tune(s).code, "max")
        s.multiplier_ready.return_value = True
        s.tab.return_value = 2
        s.item_state.return_value = ("LvMAX", None)
        for key in ("202", "200", "201"):
            action = p.tune(s)
            self.assertEqual((action.code, action.value), ("skip_item", key))
            p.commit(action)
        self.assertEqual(p.tune(s).point, (80, 317))
        s.tab.side_effect = lambda coords: 1 if len(coords) == 4 else 0
        s.item_state.return_value = ("unknown", None)
        self.assertEqual(p.tune(s).code, "wait")
        self.assertNotIn("100", p.skipped)
        s.item_state.return_value = ("active", (594, 233))
        action = p.tune(s)
        self.assertEqual(action.value, ("100", 160))
        p.commit(action)
        self.assertEqual(p.tune(s).code, "blocked")
        self.assertEqual(p.purchases, 0)
        s.ore.return_value = None
        self.assertEqual(p.tune(s).code, "wait")
        s.ore.return_value = 54
        s.item_state.return_value = ("disabled", None)
        p.commit(p.tune(s))
        self.assertEqual(p.purchases, 1)
        p.commit(p.tune(s))
        self.assertEqual(p.tune(s).code, "done")
        self.assertFalse(p.pending_quit)
        p.commit(p.tune(s))
        self.assertTrue(p.pending_quit)

    def test_unrelated_and_dimmed(self):
        for shade in (0, 110, 255):
            s = Screen(np.full((720, 1280, 3), shade, np.uint8), Mock())
            self.assertFalse(s.can_skip())
            self.assertFalse(s.tune_up())
            self.assertIsNone(s.ore())
            self.assertEqual(s.item_state(0), ("unknown", None))
            self.assertEqual(Pilot(DEFAULT).decide(s).code, "wait")

    def test_quit_scope(self):
        p = Pilot(DEFAULT)
        s = Mock()
        s.tune_up.return_value = False
        s.has.return_value = False
        s.event.return_value = s.retry_network.return_value = None
        s.discard_warning.return_value = True
        self.assertEqual(p.decide(s).code, "wait")
        p.commit(Action("done", ""))
        self.assertEqual(p.decide(s).code, "discard")
        p.commit(p.decide(s))
        self.assertEqual(p.decide(s).code, "wait")

    def test_literal_warning(self):
        if not (Path(__file__).parent / "tessdata" / "eng.traineddata").exists():
            self.skipTest("Run python build.py --ocr-only")
        im = np.full((720, 1280, 3), 238, np.uint8)
        cv2.rectangle(im, (650, 520), (850, 570), (120, 45, 245), -1)
        cv2.putText(
            im,
            "Quit with Tatsumiya Ore remaining?",
            (413, 347),
            0,
            0.73,
            (36, 36, 36),
            2,
            cv2.LINE_AA,
        )
        cv2.putText(
            im,
            "Ore will not be carried over to the next Dive.",
            (402, 403),
            0,
            0.60,
            (0, 0, 227),
            2,
            cv2.LINE_AA,
        )
        s = Screen(im, Reader())
        self.assertTrue(s.discard_warning())
        im[379:419] = 238
        self.assertFalse(s.discard_warning())

    def test_resolution(self):
        with self.assertRaises(ValueError):
            Screen(np.zeros((1080, 1440, 3)), None)

    @patch("device.locate", return_value="adb")
    def test_adb(self, _):
        d = Device(DEFAULT)
        d.run = Mock(return_value=b"emulator-5554\tdevice\nemulator-5556\tdevice\n")
        with self.assertRaises(ConnectionError):
            d.connect()
        d.serial = "emulator-5554"
        d.connect()
        d.input((590, 232))
        d.run.assert_called_with(
            "-s", "emulator-5554", "shell", "input", "tap", "590", "232"
        )

    def test_loss(self):
        p = Pilot(DEFAULT)
        p.commit(Action("battle_end", ""))
        p.commit(Action("results", "", value=0))
        self.assertTrue(p.finishing)
        p.commit(Action("complete", ""))
        self.assertEqual((p.runs, p.earned), (1, 0))
        self.assertFalse(p.finishing)

    def test_priority(self):
        s = Mock()
        s.tune_up.return_value = False
        s.has.side_effect = lambda *names, **kw: names[0] == "route"
        s.route.return_value = (
            [("event", 460, 163), ("unknown", 460, 325), ("battle", 460, 487)],
            163,
        )
        self.assertEqual(Pilot(DEFAULT).decide(s).point, (460, 325))


@unittest.skipUnless(os.getenv("MAZE_FRAMES"), "Optional local video frames")
class Replay(unittest.TestCase):
    full_hd = False

    def frame(self, t):
        path = Path(os.environ["MAZE_FRAMES"]) / f"720_{round(t * 10)}.png"
        im = cv2.imdecode(np.fromfile(str(path), np.uint8), cv2.IMREAD_COLOR)
        if self.full_hd:
            im = cv2.resize(im, (1920, 1080), interpolation=cv2.INTER_LINEAR)
        return im

    def test_perception(self):
        reader = Reader()
        for t, code in [
            (36.4, "login"),
            (48, "quest"),
            (54, "maze"),
            (91, "skip"),
            (97, "battle_end"),
            (100, "wait"),
            (181, "leave"),
            (187, "leave"),
            (195, "leave"),
            (282, "leave"),
            (293, "pick"),
            (301, "event"),
            (303, "event"),
            (363, "battle_end"),
            (375, "max"),
        ]:
            with self.subTest(t=t):
                self.assertEqual(
                    Pilot(DEFAULT).decide(Screen(self.frame(t), reader)).code, code
                )
        for t, kind in [
            (109, "battle"),
            (146, "battle"),
            (163, "boss"),
            (234, "risky"),
            (295, "event"),
            (305, "risky"),
            (321, "battle"),
            (351, "boss"),
        ]:
            with self.subTest(t=t):
                self.assertEqual(
                    Pilot(DEFAULT).decide(Screen(self.frame(t), reader)).value, kind
                )
        for t, idx in [(143, 0), (217, 2), (247, 2), (337, 2)]:
            with self.subTest(t=t):
                self.assertEqual(
                    Pilot(DEFAULT).decide(Screen(self.frame(t), reader)).point[0],
                    280 + 360 * idx,
                )
        for t, ore in [(386, 1118), (403, 616), (405.7, 1), (407, 0)]:
            self.assertEqual(Screen(self.frame(t), reader).ore(), ore)
        for t in (375, 378, 380, 407):
            self.assertFalse(
                any(Screen(self.frame(t), reader).button(i) for i in range(6))
            )

    def test_counter_160(self):
        # Assemble 1, 6, 0 from three observed balances, independent of OCR.
        scale = 1.5 if self.full_hd else 1
        image = self.frame(375)
        top, bottom = round(42 * scale), round(70 * scale)
        image[top:bottom, round(1150 * scale) : round(1254 * scale)] = 226
        for t, source, target in [
            (405.7, 1234, 1206),
            (403, 1206, 1220),
            (407, 1234, 1234),
        ]:
            x, y = round(source * scale), round(target * scale)
            image[top:bottom, y : y + round(14 * scale)] = self.frame(t)[
                top:bottom, x : x + round(14 * scale)
            ]
        s = Screen(image, Reader())
        self.assertTrue(s.tune_up())
        self.assertEqual(s.ore(), 160)
        self.assertEqual(Pilot(DEFAULT).decide(s).code, "max")

    def test_shifted_controls(self):
        reader = Reader()
        for t, code, balance in [
            (375, "max", 1118),
            (378, "section", 1118),
            (392, "buy", 1118),
            (403, "skip_item", 616),
            (405.7, "buy", 1),
            (407, "done", 0),
            (91, "skip", None),
            (74, "prepare", None),
        ]:
            image = self.frame(t)
            pilot = Pilot(DEFAULT)
            if t == 405.7:
                pilot.skipped.add("202")
            for dx, dy in ((-4, 4), (3, -2), (7, 6), (-6, -7)):
                with self.subTest(t=t, dx=dx, dy=dy):
                    screen = Screen(np.roll(image, (dy, dx), (0, 1)), reader)
                    self.assertEqual(pilot.decide(screen).code, code)
                    if balance is not None:
                        self.assertEqual(screen.ore(), balance)

    def test_tune_unknown_and_blocked(self):
        reader = Reader()
        screen = Screen(self.frame(378), reader)
        self.assertEqual(screen.item_state(0), ("disabled", None))
        self.assertEqual(Pilot({"items": ["000"]}).decide(screen).code, "skip_item")
        image = self.frame(392)
        scale = image.shape[1] / 1280
        image[
            round(325 * scale) : round(409 * scale),
            round(484 * scale) : round(710 * scale),
        ] = 235
        action = Pilot(DEFAULT).decide(Screen(image, reader))
        self.assertEqual(action.code, "wait")
        self.assertFalse(action.point)
        self.assertEqual(Pilot(DEFAULT).decide(Screen(image // 2, reader)).code, "wait")

    def test_start_area(self):
        reader = Reader()
        p = Pilot({"area": 50})
        self.assertEqual(p.decide(Screen(self.frame(74), reader)).code, "prepare")
        self.assertEqual(p.decide(Screen(self.frame(62), reader)).code, "open")
        self.assertEqual(
            Pilot({"area": 51}).decide(Screen(self.frame(79), reader)).code, "back"
        )

    def test_skip_conditions(self):
        reader = Reader()
        screen = Screen(self.frame(91), reader)
        p = Pilot(DEFAULT)
        self.assertEqual(Pilot({"skip": False}).decide(screen).code, "battle")
        action = p.decide(screen)
        self.assertEqual(action.code, "skip")
        p.commit(action)
        self.assertEqual(p.decide(screen).code, "battle")
        p.commit(Action("battle_end", ""))
        self.assertEqual(p.decide(screen).code, "skip")
        image = self.frame(91)
        scale = image.shape[1] / 1280
        image[: round(42 * scale)] = 0
        self.assertEqual(Pilot(DEFAULT).decide(Screen(image, reader)).code, "battle")
        self.assertFalse(Screen(self.frame(91) // 2, reader).can_skip())

    def test_session(self):
        # Successive ADB snapshots. The same screen persists for two polls per decision.
        seq = [
            62,
            64,
            71,
            72,
            74,
            79,
            97,
            143,
            146,
            181,
            195,
            217,
            293,
            295,
            301,
            303,
            363,
            366,
            375,
            378,
            392,
            403,
            403,
            405,
            405.7,
            407,
            411,
        ]
        d = Mock()
        d.connect.return_value = "emulator-5554"
        d.package.return_value = "test.game"
        session = Session()
        session.log = Mock()
        session.stop.wait = Mock(return_value=False)
        d.snap.side_effect = (self.frame(t) for t in seq for _ in range(2))
        session.loop(dict(DEFAULT, dry=False), d)
        self.assertEqual(session.stats["runs"], 1)
        self.assertEqual(session.stats["earned"], 1118)
        self.assertEqual(session.stats["purchases"], 3)
        self.assertEqual(d.input.call_count, len(seq) - 2)
        self.assertEqual(
            d.input.call_args_list[1].args[0],
            (828, 828, 828, 315, 180) if self.full_hd else (552, 552, 552, 210, 180),
        )
        self.assertEqual(
            d.input.call_args_list[0].args[0],
            (1677, 251) if self.full_hd else (1118, 167),
        )

    def test_dry(self):
        s = Session()
        s.log = Mock()
        s.stop.wait = Mock(side_effect=[False, False, True])
        d = Mock()
        d.connect.return_value = "emulator-5554"
        d.snap.return_value = self.frame(392)
        s.loop(DEFAULT, d)
        d.input.assert_not_called()
        d.launch.assert_not_called()


class Replay1080(Replay):
    full_hd = True


if __name__ == "__main__":
    unittest.main()
