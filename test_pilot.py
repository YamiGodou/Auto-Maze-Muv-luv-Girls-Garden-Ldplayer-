import itertools
import os
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import Mock, patch

import cv2
import numpy as np

from app import Session
from device import Device
from metrics import recent_runs
from strategy import DEFAULT, ITEMS, Action, Pilot, classify, validate
from vision import _AREA_ASPECT, _AREA_MASKS, FEATURES, Reader, Screen


def reward_overlay():
    # Synthetic geometry only. No player images are stored in the project.
    frame = np.zeros((720, 1280, 3), np.uint8)
    cv2.rectangle(frame, (420, 251), (860, 327), (240, 145, 5), -1)
    for word, x, w in (("RELIC", 472, 117), ("OBTAINED", 602, 205)):
        mask = np.zeros((42, 220), np.uint8)
        cv2.putText(mask, word, (1, 34), cv2.FONT_HERSHEY_DUPLEX, 1.2, 255, 3)
        bx, by, bw, bh = cv2.boundingRect(mask)
        patch = cv2.resize(mask[by : by + bh, bx : bx + bw], (w, 29))
        frame[275:304, x : x + w][patch > 120] = 255
    for x in (508, 647):
        cv2.rectangle(frame, (x, 348), (x + 125, 473), (211, 217, 255), -1)
    for y1, y2 in ((30, 55), (55, 30)):
        cv2.line(frame, (1225, y1), (1250, y2), (255, 255, 255), 6)
    return frame


class Policy(unittest.TestCase):
    def test_resumed_does_not_use_run_budget(self):
        for smart in (False, True):
            p = Pilot(dict(DEFAULT, smart=smart))
            p.commit(Action("done", ""))
            p.commit(Action("complete", ""))
            self.assertEqual((p.runs, p.resumed), (0, 1))
            p.commit(Action("start", ""))
            p.commit(Action("complete", ""))
            self.assertEqual((p.runs, p.resumed), (1, 1))

    def test_daily_limit_reader(self):
        reader = Mock()
        s = Screen(np.zeros((720, 1280, 3), np.uint8), reader)
        for val in ["1/1", "10/20", "0/0", "0/", "O/2", "0/2?"]:
            reader.read.return_value = "Today's Limit: " + val
            self.assertFalse(s.daily_exhausted())
        reader.read.side_effect = ["Today's Limit: 0/2", "0/2", "Today's Limit: 2/2"]
        self.assertFalse(s.daily_exhausted())
        reader.read.side_effect = ["Today's Limit: 0/2", "10/2"]
        self.assertFalse(s.daily_exhausted())
        reader.read.side_effect = ["| Today's Limit: 0/2", "0/2", "Today's Limit: 0/2", "0/2"]
        self.assertTrue(s.daily_exhausted())
        reader.read.side_effect = ["Today's Limit: 0/24", "0/24"] * 2
        self.assertTrue(s.daily_exhausted())

    def test_daily_memory(self):
        for smart in (False, True):
            cfg = dict(DEFAULT, smart=smart, items=["030"], extra=False, spend=True)
            s = Mock()
            s.tab.side_effect = lambda coords: 0 if coords[0][0] < 200 else 3
            s.item_state.return_value = ("disabled", None)
            s.ore.return_value = 40
            s.daily_exhausted.return_value = False
            p = Pilot(cfg)
            blocked = p.tune(s)
            self.assertEqual(blocked.code, "skip_item")
            p.commit(blocked)
            p.commit(Action("complete", ""))
            s.daily_exhausted.return_value = True
            exhausted = p.tune(s)
            self.assertNotEqual(blocked, exhausted)
            self.assertEqual(exhausted.exhausted_tab, "03")
            p.commit(exhausted)
            p.commit(Action("complete", ""))
            s.multiplier_ready.return_value = False
            self.assertEqual(p.tune(s).code, "done")
            self.assertEqual(Pilot(cfg).tune(s).code, "max")
            p.last_purchase = 40
            self.assertEqual(p.tune(s).code, "blocked")

    def test_hybrid_button(self):
        from vision import _BUTTON_MEANS

        reader = Mock()
        s = Screen(np.zeros((720, 1280, 3), np.uint8), reader)
        from collections import Counter

        s.hybrid_stats = Counter()
        for key, tile in _BUTTON_MEANS.items():
            reader.read.return_value = "Buy"
            self.assertFalse(s.hybrid_button(tile, key))
            reader.read.return_value = key
            self.assertTrue(s.hybrid_button(tile, key))
            self.assertFalse(s.hybrid_button(np.zeros_like(tile), key))

        self.assertEqual(s.hybrid_stats["accepted"], len(_BUTTON_MEANS))
        self.assertEqual(s.hybrid_stats["button"], 3 * len(_BUTTON_MEANS))
        self.assertEqual(s.hybrid_stats["uncertain_frames"], 1)

    def test_progress_blank_only(self):
        reader = Mock()
        s = Screen(np.zeros((720, 1280, 3), np.uint8), reader)
        reader.read.side_effect = ["", "15/15", "15/15", "15/15"]
        self.assertEqual(s.run_progress(), (15, 15))
        reader.read.side_effect = ["", "1/15", "15/15", "15/15"]
        self.assertIsNone(s.run_progress())

    def test_shifted_turn_hybrid(self):
        x, y, w, h, ref = FEATURES["turn"]
        im = np.full((720, 1280, 3), 180, np.uint8)
        im[y + 5 : y + 5 + h, x + 5 : x + 5 + w] = np.where(ref > 200, 255, 180)[
            :, :, None
        ]
        im[51:82, 1152:1250] = (210, 120, 10)
        im[58:64, 1160:1215] = 255
        for enabled in [True, False]:
            s = Screen(im, None)
            s.scores["skip"] = 0.91
            self.assertEqual(s.can_skip(), enabled)
            self.assertEqual("turn_hybrid" in s.details, enabled)
            im[51:82, 1152:1250] //= 2

    def test_daily_batch(self):
        for smart in (True, False):
            p = Pilot(
                {
                    "smart": smart,
                    "items": ["000", "001", "002", "003", "010"],
                    "extra": False,
                }
            )
            s = Mock()
            s.ore.return_value = 60
            s.tab.return_value = 0
            states = ["disabled", "unavailable", "active", "disabled"]
            s.item_state.side_effect = lambda slot, states=states: (
                states[slot],
                (594, 233),
            )
            a = p.tune(s)
            self.assertEqual(
                a.daily_batch, (("000", "disabled"), ("001", "unavailable"))
            )
            self.assertFalse(p.skipped)
            states[1] = "unknown"
            self.assertNotEqual(a, p.tune(s))
            states[1] = "unavailable"
            p.commit(a)
            self.assertEqual(p.tune(s).code, "buy")
            self.assertFalse(p.maxed)
            p.commit(Action("complete", ""))
            self.assertFalse(p.skipped)
            states[2] = "disabled"
            self.assertEqual(len(p.tune(s).daily_batch), 4)

    def test_hybrid_requires_ocr(self):
        from vision import _TITLE_MEANS, hybrid_title

        for tile, name in zip(_TITLE_MEANS, ("RELICOBTAINED", "RELICLOST")):
            self.assertEqual(hybrid_title(tile), name)
        self.assertIsNone(hybrid_title(np.zeros((20, 235), np.uint8)))
        with patch("vision.hybrid_title", return_value="RELICOBTAINED"):
            for second, ok in [("RELIC OBTAINED", True), ("BUY", False)]:
                reader = Mock()
                reader.read.side_effect = ["OTHER", second]
                s = Screen(reward_overlay(), reader)
                self.assertEqual(s.relic_popup(), ok)
                if ok:
                    self.assertEqual(s.details["relic_method"], "hybrid+ocr")
            reader = Mock()
            reader.read.return_value = "SELECT"
            self.assertFalse(Screen(reward_overlay(), reader).relic_popup())
            self.assertEqual(reader.read.call_count, 1)

    def test_run_result_needs_evidence(self):
        r = Mock()
        s = Screen(np.zeros((720, 1280, 3), np.uint8), r)
        banner = s.gray[:200]
        for reads, expected in [
            (["0/15", "0/15", "DEFEAT", "DEFEAT"], "defeat"),
            (["0/15", "0/15", "VICTORY"], "unknown"),
            (["15/15", "15/15", "DEFEAT", "DEFEAT"], "unknown"),
            (["15/15", "1/15"], "unknown"),
        ]:
            r.read.side_effect = reads
            self.assertEqual(s.run_result(banner), expected)

    def test_daily_disk_unit(self):
        for key, x in [("020", 552), ("030", 706)]:
            p = Pilot({"items": [key]})
            im = np.full((720, 1280, 3), 230, np.uint8)
            s = Screen(im, Mock())
            s.ore = lambda: 40
            s.multiplier_ready = lambda: True
            s.im[215:245, 15:146] = (255, 151, 0)
            s.im[110:138, 180:306] = (255, 151, 0)
            self.assertEqual(p.tune(s).point, (x, 124))
            s.gray[110:138, x - 62 : x + 62] = 75
            self.assertEqual(p.tune(s).code, "skip_item")
            s.im[110:138, 180:306] = 230
            s.im[110:138, x - 62 : x + 62] = (255, 151, 0)
            s.item_state = lambda slot, key=key: (
                ("disabled", None) if key == "030" else ("active", (594, 233))
            )
            self.assertEqual(p.tune(s).code, "skip_item" if key == "030" else "buy")

    def test_achievement_needs_title_and_close(self):
        frame = np.zeros((720, 1280, 3), np.uint8)
        frame[30:95, 300:980] = (250, 135, 5)
        frame[95:690, 300:980] = 235
        reader = Mock()
        p = Pilot(DEFAULT)
        p.commit(Action("done", ""))
        for title, button in (("Info", "Close"), ("Achievements Unlocked", "OK")):
            reader.read.side_effect = [title, button]
            self.assertFalse(Screen(frame, reader).achievements_unlocked())
        reader.read.side_effect = ["Achievements Unlocked", "Close"]
        s = Screen(cv2.resize(frame, (1920, 1080)), reader)
        action = p.decide(s)
        self.assertEqual(
            (action.code, s.native(action.point)), ("achievement", (960, 974))
        )
        p.commit(action)
        self.assertEqual(p.runs, 0)
        self.assertTrue(p.finishing)
        reader.read.side_effect = ["", "Achievements Unlocked", "", "Close"]
        self.assertTrue(Screen(frame, reader).achievements_unlocked())
        reader.read.reset_mock()
        self.assertFalse(Screen(frame // 2, reader).achievements_unlocked())
        reader.read.assert_not_called()

    def test_turn_strokes_on_bright_effect(self):
        x, y, w, h, ref = FEATURES["turn"]
        frame = np.zeros((720, 1280, 3), np.uint8)
        frame[y : y + h, x : x + w] = np.where(ref > 200, 255, 182)[:, :, None]
        frame[51:82, 1152:1250] = (210, 120, 10)
        frame[58:64, 1160:1215] = 255
        s = Screen(frame, None)
        s.scores["skip"] = 0.91
        self.assertEqual(s.score("turn"), 0)
        self.assertTrue(s.can_skip())
        self.assertGreater(s.details["turn_strokes"], 0.5)
        for dimmed in (True, False):
            negative = frame.copy()
            if dimmed:
                negative[51:82, 1152:1250] //= 2
            else:
                negative[y : y + h, x : x + w] = 240
            s = Screen(negative, None)
            s.scores["skip"] = 0.91
            self.assertFalse(s.can_skip())

    def test_area_needs_both_edges_and_correct_lobby(self):
        frame = np.zeros((720, 1280, 3), np.uint8)
        frame[282:285, 343:369] = (245, 180, 10)
        self.assertFalse(Screen(frame, None).selected_area(320))
        frame[352:355, 343:369] = (245, 180, 10)
        s = Screen(frame, None)
        self.assertTrue(s.selected_area(320))
        s.scores.update(choose=1, confirm=1)
        s.area_rows = lambda: [(51, 245), (50, 320), (49, 395)]
        p = Pilot(DEFAULT)
        verify = p.decide(s)
        self.assertEqual(verify.code, "verify")
        p.commit(verify)
        s.scores.update(choose=0, dive=1, selectArea=1, prepare=1)
        s.lobby_area = lambda: 51
        self.assertEqual(p.decide(s).code, "open")
        s.lobby_area = lambda: 50
        self.assertEqual(p.decide(s).code, "prepare")
        s.scores["choose"] = 1
        s.area_rows = lambda: [(53, 245), (52, 320), (51, 395)]
        self.assertEqual(p.decide(s).point, (552, 552, 552, 402, 560))
        s.area_rows = lambda: [(51, 245), (49, 395)]
        self.assertEqual(p.decide(s).code, "wait")

    def test_balance_must_stabilize_before_max(self):
        d = Mock()
        d.connect.return_value = "emulator-5554"
        d.package.return_value = "test.game"
        d.snap.return_value = np.zeros((720, 1280, 3), np.uint8)
        readings = iter([1585, 1555, 1555])

        def ore(s):
            value = next(readings)
            s.details.update(ore_remaining=value, balance_reader="OCR")
            return value

        with (
            TemporaryDirectory() as root,
            patch.object(Screen, "tune_up", return_value=True),
            patch.object(Screen, "ore", ore),
            patch("app.Reader"),
        ):
            session = Session(root=Path(root))
            session.log = Mock()
            session.stop.wait = Mock(side_effect=[False, False, False, True])
            session.loop(dict(DEFAULT, dry=False), d)
            d.input.assert_called_once_with((1242, 124))
            self.assertEqual(d.snap.call_count, 3)
            d.package.assert_called_once()
            balances = [
                c.args[0]
                for c in session.log.call_args_list
                if c.args[0].startswith("Tune-up ·")
            ]
            self.assertEqual(balances, ["Tune-up · 1555 Ore · OCR"])

    def test_reward_overlay(self):
        reader = Mock()
        reader.read.return_value = ""  # exercise the stylized-font fallback
        frame = reward_overlay()
        for dx, dy in ((0, 0), (-6, 5), (5, -6)):
            shifted = np.roll(frame, (dy, dx), axis=(0, 1))
            for im in (shifted, cv2.resize(shifted, (1920, 1080))):
                screen = Screen(im, reader)
                a = Pilot(DEFAULT).decide(screen)
                self.assertEqual(a.code, "relic_obtained")
                self.assertEqual(
                    screen.native(a.point),
                    (300, 550) if im.shape[0] == 720 else (450, 825),
                )
        for region in (
            (slice(18, 68), slice(1212, 1262)),
            (slice(248, 320), slice(400, 880)),
            (slice(341, 483), slice(480, 790)),
        ):
            other = frame.copy()
            other[region] = 0
            self.assertFalse(Screen(other, reader).relic_popup())
        reader.read.return_value = "OTHER MESSAGE"
        self.assertFalse(Screen(frame, reader).relic_popup())
        reader.read.return_value = ""
        frame[275:304, 470:810] = 255
        self.assertFalse(Screen(frame, reader).relic_popup())

    def test_dim_reward_needs_exact_heading_and_card(self):
        reader = Mock()
        frame = reward_overlay()
        frame[340:490, 490:800] = 0
        reader.read.return_value = "RELIC OBTAINED"
        self.assertFalse(Screen(frame, reader).relic_popup())
        for centers in [(640,), (570, 710)]:
            dim = frame.copy()
            for x in centers:
                dim[348:474, x - 63 : x + 63] = (40, 40, 38)
                dim[348:474, x - 11 : x + 11] = 220
            for im in (dim, cv2.resize(dim, (1920, 1080))):
                reader.read.return_value = "RELIC OBTAINED"
                s = Screen(im, reader)
                self.assertEqual(Pilot(DEFAULT).decide(s).code, "relic_obtained")
                self.assertLess(s.details["relic_light"], 0.16)
                self.assertGreaterEqual(s.details["relic_edges"], 0.5)
                for title in ("", "ITEM OBTAINED", "RELIC"):
                    reader.read.return_value = title
                    self.assertFalse(Screen(im, reader).relic_popup())

    def test_compact_rewards_and_loss(self):
        reader = Mock()
        for dual in (False, True):
            im = reward_overlay()
            im[:, 400:880] = 0
            y = 203 if dual else 305
            im[y - 29 : y + 29, 430:850] = (245, 155, 10)
            im[y - 10 : y + 11, 510:770] = 255
            for x in [532, 640, 748] if dual else [640]:
                im[y + 47 : y + 143, x - 48 : x + 48] = 230
            if dual:
                im[380:435, 440:840] = (60, 45, 240)
                im[393:423, 491:789] = 255
                im[454:550, 592:688] = 230
            for raw in [im, cv2.resize(im, (1920, 1080))]:
                reader.read.side_effect = ["RELIC OBTAINED", "RELIC LOST"]
                s = Screen(raw, reader)
                p = Pilot(DEFAULT)
                a = p.decide(s)
                self.assertEqual(a.code, "relic_obtained")
                self.assertEqual(a.value, "gain_loss" if dual else "compact")
                p.commit(a)
                reader.read.side_effect = ["RELIC OBTAINED", "RELIC LOST"]
                self.assertEqual(p.decide(Screen(raw, reader)).code, "wait")
                reader.read.side_effect = ["ITEM OBTAINED"]
                self.assertFalse(Screen(raw, reader).relic_popup())
                if dual:
                    reader.read.side_effect = ["RELIC OBTAINED", "RELIC SELECT"]
                    self.assertFalse(Screen(raw, reader).relic_popup())
            im[y + 45 : y + 145, 580:700] = 0
            reader.read.side_effect = ["RELIC OBTAINED", "RELIC LOST"]
            self.assertFalse(Screen(im, reader).relic_popup())

    def test_loss_and_unfamiliar_overlay(self):
        reader = Mock()
        im = reward_overlay()
        blue = (im[:, :, 0] == 240) & (im[:, :, 2] == 5)
        im[blue] = (45, 55, 225)
        im[340:490, 490:800] = 0
        im[348:474, 577:703] = 230
        reader.read.return_value = "RELIC LOST"
        for icon in (5, 135, 255):
            im[382:437, 602:678] = icon
            s = Screen(im, reader)
            self.assertEqual(Pilot(DEFAULT).decide(s).value, "loss")
        reader.read.return_value = "OTHER RESULT"
        self.assertFalse(Screen(im, reader).relic_popup())
        x, y, w, h, ref = FEATURES["eventNext"]
        im[y : y + h, x : x + w] = cv2.resize(ref, (w, h))[:, :, None] // 3
        self.assertTrue(Screen(im, reader).relic_popup())
        for label in ("RELIC SELECT", "CONFIRM", "BUY", "DISCARD", "CHOOSE"):
            reader.read.return_value = label
            self.assertEqual(Pilot(DEFAULT).decide(Screen(im, reader)).code, "wait")
        reader.read.return_value = "OTHER RESULT"
        im[565:620, 490:790] = (154, 50, 255)
        self.assertFalse(Screen(im, reader).relic_popup())

    def test_recovery_is_bounded_and_requires_same_popup(self):
        reader = Mock()
        reader.read.return_value = "RELIC OBTAINED"
        im = reward_overlay()
        for recover in (True, False):
            p = Pilot(dict(DEFAULT, recover=recover))
            s = Screen(im, reader)
            a = p.decide(s)
            p.commit(a, s)
            self.assertEqual(p.decide(Screen(im, reader), 2).code, "wait")
            other = im.copy()
            other[360:454, 520:620] = 0
            self.assertEqual(p.decide(Screen(other, reader), 5).code, "wait")
            again = Screen(im, reader)
            retry = p.decide(again, 5)
            self.assertEqual(retry.code, "close_result" if recover else "wait")
            if recover:
                self.assertEqual(retry.point, again.close_point)
                p.commit(retry, again)
                self.assertEqual(p.decide(Screen(im, reader), 10).code, "wait")
            route = Screen(np.zeros_like(im), reader)
            route.scores.update(route=1, routeBtn=1)
            route.route = lambda: ([("event", 460, 163)], 163)
            self.assertEqual(p.decide(route).code, "route")

    def test_next_requires_panel_and_fresh_content(self):
        im = np.zeros((720, 1280, 3), np.uint8)
        im[240:280, 600:1250] = (245, 155, 10)
        im[330:345, 688:813] = 235
        im[650:683, 1050:1250] = (154, 50, 255)

        def read(frame):
            s = Screen(frame, Mock())
            s.scores["eventNext"] = 0.93
            return s

        p = Pilot(DEFAULT)
        s = read(im)
        a = p.decide(s)
        self.assertEqual((a.value, a.point), ("next", (1153, 667)))
        p.commit(a, s)
        self.assertEqual(p.decide(read(im), 2).code, "wait")
        changed = im.copy()
        changed[395:424, 668:1000] = 235
        self.assertEqual(p.decide(read(changed)).value, "next")
        no_header = im.copy()
        no_header[:300] = 0
        self.assertIsNone(read(no_header).event())
        dim = im.copy()
        dim[630:] //= 3
        self.assertIsNone(read(dim).event())
        self.assertIsNone(read(dim).event(next_only=True))

    def test_dry_overlay_zero_inputs(self):
        d = Mock()
        d.connect.return_value = "emulator-5554"
        d.snap.return_value = reward_overlay()
        with TemporaryDirectory() as tmp:
            s = Session(root=Path(tmp))
            s.stop.wait = Mock(side_effect=[False] * 4 + [True])
            s.loop(dict(DEFAULT, dry=True), d)
        d.input.assert_not_called()

    def test_auto_dialog_needs_preparation_and_specific_text(self):
        frame = np.zeros((720, 1280, 3), np.uint8)
        for name in ("prep", "explore"):
            x, y, w, h, ref = FEATURES[name]
            frame[y : y + h, x : x + w] = cv2.resize(ref, (w, h))[:, :, None] * 0.4
        frame[136:192, 310:968] = (230, 160, 20)
        reader = Mock()
        texts = ["Select auto-formation type", "Attack Defense Balance", "Cancel"]
        for i in range(3):
            wrong = texts.copy()
            wrong[i] = "Other"
            reader.read.side_effect = wrong
            self.assertFalse(Screen(frame, reader).auto_dialog())
        reader.read.side_effect = texts
        self.assertTrue(Screen(frame, reader).auto_dialog())
        frame[10:52, 100:319] = 255
        self.assertFalse(Screen(frame, reader).auto_dialog())

    def test_area_glyph_combinations(self):
        # Render normalized feature vectors as artificial test inputs.
        reader = Mock()
        for area in (1, 7, 10, 23, 48, 50, 51, 60, 70, 97, 110, 170, 200, 201, 1001):
            frame = np.full((720, 1280, 3), 220, np.uint8)
            x = 1160
            for ch in reversed(str(area)):
                n = int(ch)
                h = 56
                w = round(h * _AREA_ASPECT[n] / 100)
                mask = cv2.resize(
                    _AREA_MASKS[n].reshape(16, 12),
                    (w, h),
                    interpolation=cv2.INTER_NEAREST,
                )
                frame[230 : 230 + h, x - w : x] = np.where(mask, 55, 220)[:, :, None]
                x -= w + 7
            reader.number.return_value = area
            for im in (frame, cv2.resize(frame, (1920, 1080))):
                self.assertEqual(Screen(im, reader).lobby_area(), area)
        frame[221:300, 918:1145] = 0
        self.assertIsNone(Screen(frame, reader).lobby_area())

    def test_area_list_above_200(self):
        for first in (203, 1002):
            frame = np.full((720, 1280, 3), 240, np.uint8)
            for i in range(5):
                cv2.putText(
                    frame,
                    str(first - i),
                    (435, 212 + 75 * i),
                    cv2.FONT_HERSHEY_DUPLEX,
                    0.85,
                    (30, 30, 30),
                    2,
                )
            reader = Mock()
            reader.read.side_effect = [str(first - i) for i in range(5)]
            with patch("vision.digits", return_value=(None, 4)):
                rows = Screen(frame, reader).area_rows()
            self.assertEqual([v for v, y in rows], list(range(first, first - 5, -1)))

    def test_area_search_only_counts_committed_actions(self):
        p = Pilot(dict(DEFAULT, area=70))
        for first in (200, 180, 167, 154, 141, 130, 115, 98, 83, 84, 83, 85):
            a = Action("scroll", "", value=first)
            self.assertFalse(p.area_exhausted(a))
            p.commit(a)
        self.assertTrue(p.area_exhausted(Action("scroll", "", value=83)))
        self.assertFalse(p.area_exhausted(Action("scroll", "", value=75)))
        for code in ("open", "verify", "back"):
            a = Action(code, "")
            for i in range(2):
                self.assertFalse(p.area_exhausted(a))
                p.commit(a)
            self.assertTrue(p.area_exhausted(a))
        p.commit(Action("start", ""))
        self.assertFalse(p.area_exhausted(Action("open", "")))

    def test_area_confirmation_loop_stops_without_exploring(self):
        lobby = np.zeros((720, 1280, 3), np.uint8)
        listing = lobby.copy()
        listing[0, 0] = 255

        def screen(im, reader):
            s = Screen(im, reader)
            if im[0, 0, 0]:
                s.scores.update(choose=1, confirm=1)
                s.area_rows = lambda: [(71, 245), (70, 320), (69, 395)]
                s.selected_area = lambda y: True
            else:
                s.scores.update(dive=1, selectArea=1, prepare=1)
                s.lobby_area = lambda: 10
            return s

        d = Mock()
        d.connect.return_value = "emulator-5554"
        d.package.return_value = "test.game"
        d.snap.side_effect = [lobby, lobby, listing, listing] * 2 + [lobby, lobby]
        with TemporaryDirectory() as tmp, patch("app.Screen", side_effect=screen):
            session = Session(root=Path(tmp))
            session.stop.wait = Mock(return_value=False)
            with self.assertRaisesRegex(RuntimeError, "Area 70"):
                session.loop(dict(DEFAULT, area=70, dry=False), d)
            self.assertEqual(
                [c.args[0] for c in d.input.call_args_list],
                [(1118, 167), (757, 650)] * 2,
            )
            self.assertIn(
                "đọc 10", (session.logs_dir / "session.log").read_text("utf-8")
            )
            self.assertFalse(list(Path(tmp).rglob("*.png")))

    def test_preparation_ocr_rejects_partial_numbers(self):
        reader = Mock()
        s = Screen(np.zeros((720, 1280, 3), np.uint8), reader)
        s.scores.update(prep=1, explore=1)
        p = Pilot({"area": 201})
        for text, cmd in (
            ("Area 201", "start"),
            ("Area 201B", "wait"),
            ("Area 201 0", "wait"),
            ("Area 20", "back"),
            ("Area 0", "wait"),
        ):
            reader.read.return_value = text
            self.assertEqual(p.decide(s).code, cmd)

    def test_limits(self):
        for v in (1, 200, 201, 1001):
            self.assertEqual(validate({"area": v})["area"], v)
        for bad in (
            {"area": 0},
            {"area": -1},
            {"area": 1.5},
            {"area": True},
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
        self.assertIsNone(classify("Override", "Deals DMG using ally ATK"))
        self.assertIsNone(
            classify("", "Deals 40 DMG to enemies based on average ally ATK.")
        )
        self.assertEqual(
            classify("Double Strike", "Increases the following ATK by 50%"), "atk"
        )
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
        s.relic_popup.return_value = False
        s.details = {}
        s.achievements_unlocked.return_value = False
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
        p.commit(Action("start", ""))
        p.commit(Action("battle_end", ""))
        p.commit(Action("results", "", value=0))
        self.assertTrue(p.finishing)
        p.commit(Action("complete", ""))
        self.assertEqual((p.runs, p.earned), (1, 0))
        self.assertFalse(p.finishing)

    def test_priority(self):
        s = Mock()
        s.relic_popup.return_value = False
        s.details = {}
        s.achievements_unlocked.return_value = False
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

    def test_unknown_route_only_with_active_selection(self):
        s = Screen(self.frame(234), Reader())
        _, selected = s.route()
        pilot = Pilot(DEFAULT | {"smart": True})
        with patch.object(s, "route", return_value=([], selected)):
            self.assertEqual(pilot.decide(s, 1).code, "wait")
            self.assertEqual(pilot.decide(s, 6).point, (1160, 655))
            self.assertEqual(Pilot(DEFAULT).decide(s, 6).code, "wait")
            s.im[640:676, 1070:1250] = 0
            self.assertEqual(pilot.decide(s, 6).code, "wait")

    def test_smart_exit_layout_and_offset(self):
        reader = Reader()
        pilot = Pilot(DEFAULT | {"smart": True})
        for t, panel in (
            (181, "support"),
            (187, "support_list"),
            (195, "shop"),
            (282, "support"),
        ):
            for dy in (0, 5):
                shift = round(dy * 1.5) if self.full_hd else dy
                screen = Screen(np.roll(self.frame(t), shift, axis=0), reader)
                a = pilot.decide(screen)
                self.assertEqual((a.code, a.value), ("leave", panel))
                self.assertLessEqual(abs(a.point[1] - 670 - dy), 1)
        for t in (54, 91, 191, 234, 293, 301, 375):
            self.assertIsNone(Screen(self.frame(t), reader).maze_exit())

    def test_smart_support_shop_route(self):
        for support in (181, 187):
            with self.subTest(support=support):
                self.check_support_to_shop(support)

    def check_support_to_shop(self, support):
        with TemporaryDirectory() as tmp:
            session = Session(root=tmp)
            device = Mock()
            device.connect.return_value = "emulator-5554"
            device.package.return_value = "test.game"
            frames = [self.frame(t) for t in (support, 195, 234)]
            device.snap.side_effect = lambda: frames[device.input.call_count]
            clock = [0]

            def wait(delay):
                clock[0] += delay
                return clock[0] > 20 or device.input.call_count == 3

            session.stop.wait = wait
            with patch("app.time.monotonic", side_effect=lambda: clock[0]):
                session.loop(
                    DEFAULT | {"smart": True, "dry": False, "smart_mode": "ore"},
                    device,
                )
            point = (1725, 1005) if self.full_hd else (1150, 670)
            self.assertEqual(device.input.call_count, 3)
            self.assertEqual(
                [c.args[0] for c in device.input.call_args_list[:2]], [point, point]
            )
            self.assertTrue(any("rời Shop" in line for line in session.logs))
            self.assertTrue(any("Risky Battle" in line for line in session.logs))
            self.assertEqual(session.stats["recoveries"], 0)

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

    def test_slow_prepare_and_home_recovery(self):
        reader = Reader()
        lobby, prep, home, quest = [
            Screen(self.frame(t), reader) for t in (74, 77, 48, 54)
        ]
        for recover in (False, True):
            p = Pilot(dict(DEFAULT, recover=recover))
            p.commit(p.decide(lobby))
            self.assertEqual(p.decide(lobby, 14).code, "wait")
            for t in (91, 301, 375):
                self.assertFalse(p.decide(Screen(self.frame(t), reader), 20).point)
            if recover:
                for frame, code in (
                    (lobby, "recover_home"),
                    (home, "quest"),
                    (quest, "maze"),
                    (lobby, "returned"),
                    (lobby, "prepare"),
                ):
                    a = p.decide(frame, 16)
                    self.assertEqual(a.code, code)
                    p.commit(a)
            self.assertFalse(p.decide(lobby, 25).point)
            self.assertEqual(p.runs, 0)
            a = p.decide(prep)
            self.assertEqual(a.code, "start")
            p.commit(a, prep)
            self.assertFalse(p.decide(prep).point)
            self.assertFalse(p.decide(lobby).point)
            p.commit(Action("complete", ""))
            self.assertEqual(p.decide(lobby).code, "prepare")

    def test_auto_recovery_checks_team(self):
        reader = Reader()
        prep = Screen(self.frame(77), reader)
        p = Pilot(DEFAULT)
        p.commit(Action("prepare", ""))
        dialog = Screen(self.frame(77) // 3, reader)
        dialog.auto_dialog = lambda: True
        a = p.decide(dialog)
        self.assertEqual(a.code, "close_auto")
        p.commit(a, dialog)
        self.assertFalse(p.decide(dialog, 17).point)
        self.assertEqual(p.decide(prep).code, "start")
        changed = prep.im.copy()
        changed[425:504, 65:232] = 0
        self.assertFalse(p.decide(Screen(changed, reader), 20).point)
        self.assertFalse(Pilot(dict(DEFAULT, recover=False)).decide(dialog).point)

    def test_prepare_uncertain_delivery_stops(self):
        d = Mock()
        d.connect.return_value = "sample"
        d.package.return_value = "game"
        d.snap.return_value = self.frame(74)
        d.input.side_effect = ConnectionError()
        with TemporaryDirectory() as tmp:
            s = Session(root=Path(tmp))
            s.stop.wait = Mock(return_value=False)
            with self.assertRaisesRegex(RuntimeError, "Mất kết nối khi chuyển màn"):
                s.loop(dict(DEFAULT, dry=False), d)
        d.input.assert_called_once()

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

    def test_shifted_result_page(self):
        reader = Reader()
        base = self.frame(303)
        k = 1.5 if self.full_hd else 1
        for dx, dy in [(-42, -22), (16, 12)]:
            shifted = np.roll(base, (round(dy * k), round(dx * k)), axis=(0, 1))
            s = Screen(shifted, reader)
            a = Pilot(DEFAULT).decide(s)
            self.assertEqual(a.value, "next")
            self.assertLessEqual(abs(a.point[0] - 1153 - dx), 4)
            self.assertLessEqual(abs(a.point[1] - 667 - dy), 4)
            shifted[round(580 * k) :] //= 3
            self.assertIsNone(Screen(shifted, reader).event(next_only=True))

    def test_far_next(self):
        reader = Reader()
        s = Screen(self.frame(303), reader)
        frame = s.im.copy()
        frame[530:, 810:] = 0
        frame[530:605, 940:1185] = s.im[630:705, 1030:1275]
        shifted = Screen(frame, reader)
        self.assertIsNotNone(shifted.event(next_only=True))
        self.assertEqual(shifted.details.get("hybrid_button"), "next")
        frame[530:605] //= 3
        self.assertIsNone(Screen(frame, reader).event(next_only=True))

    def test_resume_barter(self):
        # A new session can start on the overlay with no previous action.
        overlay = reward_overlay()
        if self.full_hd:
            overlay = cv2.resize(overlay, (1920, 1080))
        dark = self.frame(303) // 3
        next_frame = self.frame(303)
        d = Mock()
        d.connect.return_value = "emulator-5554"
        d.package.return_value = "test.game"
        d.snap.side_effect = [overlay, overlay, dark, dark, next_frame, next_frame]
        with TemporaryDirectory() as tmp:
            session = Session(root=Path(tmp))
            session.stop.wait = Mock(side_effect=[False] * 6 + [True])
            session.loop(dict(DEFAULT, dry=False, performance="performance"), d)
            self.assertFalse((Path(tmp) / "dataset").exists())
        self.assertEqual(
            [call.args[0] for call in d.input.call_args_list],
            [(450, 825), (1730, 1001)] if self.full_hd else [(300, 550), (1153, 667)],
        )

    def test_boss_sequence(self):
        reader = Reader()
        for t in (171, 172, 358, 360):
            self.assertTrue(Screen(self.frame(t), reader).can_skip())
        for t in (359, 361, 363):
            self.assertFalse(Screen(self.frame(t), reader).can_skip())
        # The battle UI remains available after an early tap. Simulate a slow
        # response, then a result. A single covered frame must break a pair.
        seq = [
            351,
            351,
            358,
            359,
            358,
            358,
            360,
            360,
            360,
            360,
            360,
            360,
            360,
            360,
            360,
            360,
            361,
            363,
            363,
        ]
        d = Mock()
        d.connect.return_value = "emulator-5554"
        d.package.return_value = "test.game"
        d.snap.side_effect = (self.frame(t) for t in seq)
        with TemporaryDirectory() as tmp:
            session = Session(root=Path(tmp))
            session.consent.set()
            clock = [0.0]

            def wait(delay):
                clock[0] += delay + 0.4
                return d.snap.call_count >= len(seq)

            session.stop.wait = wait
            taps = []
            d.input.side_effect = lambda point: taps.append(
                (d.snap.call_count, clock[0], point)
            )
            with patch("app.time.monotonic", side_effect=lambda: clock[0]):
                session.loop(dict(DEFAULT, dry=False, performance="performance"), d)
            self.assertEqual(taps[1][0], 6)
            skip = [
                t
                for _, t, pt in taps
                if pt == ((1802, 99) if self.full_hd else (1201, 66))
            ]
            self.assertEqual(len(skip), 3)
            self.assertTrue(all(b - a >= 1.5 for a, b in itertools.pairwise(skip)))
            self.assertEqual(session.stats["quick"], 1)
            self.assertEqual(session.stats["skip_battles"], 1)
            self.assertEqual({f.parent.name for f in session.dataset.files()}, {"boss"})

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
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        session = Session(root=Path(folder.name))
        session.log = Mock()
        clock = [1.0]

        def wait(delay):
            clock[0] += delay + 0.4  # simulated capture and ADB latency
            return False

        session.stop.wait = wait
        d.snap.side_effect = (self.frame(t) for t in seq for _ in range(2))
        with patch("app.time.monotonic", side_effect=lambda: clock[0]):
            session.loop(dict(DEFAULT, dry=False), d)
        self.assertGreater(session.stats["last_run"], 0)
        self.assertEqual(session.stats["saved"], 0)
        self.assertEqual(session.stats["runs"], 1)
        history = recent_runs(session.logs_dir / "runs.csv")
        self.assertEqual(len(history), 1)
        self.assertEqual(history[0]["status"], "complete")
        self.assertEqual(history[0]["results_ore"], "1118")
        self.assertEqual(history[0]["result"], "clear")
        self.assertEqual(history[0]["purchases"], "3")
        self.assertEqual(session.stats["earned"], int(history[0]["settled_ore"]))
        self.assertEqual(session.stats["measured"], 1)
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
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        s = Session(root=Path(folder.name))
        s.log = Mock()
        s.stop.wait = Mock(side_effect=[False, False, True])
        d = Mock()
        d.connect.return_value = "emulator-5554"
        d.snap.return_value = self.frame(392)
        s.loop(dict(DEFAULT, dry=True), d)
        self.assertFalse((s.logs_dir / "runs.csv").exists())
        d.input.assert_not_called()
        d.launch.assert_not_called()


class Replay1080(Replay):
    full_hd = True


if __name__ == "__main__":
    unittest.main()
