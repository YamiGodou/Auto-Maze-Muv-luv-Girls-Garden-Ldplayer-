"""Read an English Maze Dive screen using 1280x720 reference coordinates. No Android input here."""

import base64
import json
import re
import zlib
from collections import Counter
from pathlib import Path

import cv2 as cv
import numpy as np
import tesserocr

ROOT = Path(__file__).resolve().parent
FEATURES = {}
LOCAL = {
    "done",
    "ore",
    "mult",
    "maxText",
    "suspend",
    "tune",
    "skip",
    "turn",
    "prepare",
    "selectArea",
    "dive",
    "area0",
    "area1",
    "area5",
    "results",
    "report",
    "next",
    "resultsNext",
    "eventNext",
    "oreLabel",
}
for name, (x, y, w, h, n, data) in json.loads(
    (ROOT / "features.json").read_text()
).items():
    pixels = np.frombuffer(zlib.decompress(base64.b64decode(data)), np.uint8).reshape(
        -1, n
    )
    FEATURES[name] = (x, y, w, h, pixels * 8 + 4)


# Small per-digit nearest-neighbour classifier. Each sample is a 12 × 16
# foreground mask plus its original width/height ratio. No external runtime.
_SAMPLES = json.loads((ROOT / "digits.json").read_text("utf-8"))
_LABELS = np.array([d for d, _, _ in _SAMPLES])
_ASPECT = np.array([a for _, a, _ in _SAMPLES])
_BITMAPS = np.unpackbits(
    np.frombuffer(b"".join(bytes.fromhex(bits) for _, _, bits in _SAMPLES), np.uint8)
).reshape(-1, 192)


def digits(patch, threshold, height):
    """Reject ambiguous characters so the reader can fall back to Tesseract."""
    _, _, components, _ = cv.connectedComponentsWithStats(
        (patch < threshold).astype(np.uint8)
    )
    boxes = sorted(
        (x, y, w, h)
        for x, y, w, h, n in components[1:]
        if height * 0.70 <= h <= height * 1.3 and n >= 16 and w >= 2
    )
    text = ""
    for x, y, w, h in boxes:
        glyph = cv.resize(
            patch[y : y + h, x : x + w], (12, 16), interpolation=cv.INTER_AREA
        )
        distances = np.count_nonzero(_BITMAPS != (glyph < threshold).ravel(), axis=1)
        distances = distances + 0.75 * np.abs(_ASPECT - 100 * w / h)
        best = distances.argmin()
        label = _LABELS[best]
        if (
            distances[best] > 40
            or distances[_LABELS != label].min() - distances[best] < 8
        ):
            return None, len(boxes)
        text += str(label)
    return (int(text) if text else None), len(boxes)


class Reader:
    def __init__(self):
        self.api = tesserocr.PyTessBaseAPI(path=str(ROOT / "tessdata"), lang="eng")

    def read(self, im, mode=7, chars="", scale=3):
        a = cv.resize(im, None, fx=scale, fy=scale, interpolation=cv.INTER_CUBIC)
        if a.ndim == 3:
            a = cv.cvtColor(a, cv.COLOR_BGR2GRAY)
        a = cv.copyMakeBorder(a, 15, 15, 15, 15, cv.BORDER_CONSTANT, value=255)
        self.api.SetPageSegMode(mode)
        self.api.SetVariable("tessedit_char_whitelist", chars)
        data = a.tobytes()
        self.api.SetImageBytes(data, a.shape[1], a.shape[0], 1, a.shape[1])
        return self.api.GetUTF8Text().strip()

    def number(self, im):
        s = self.read(im, chars="0123456789,").replace(",", "")
        if not s:
            s = self.read(im, mode=13, chars="0123456789")
        return int(s) if s.isdigit() else None


class Screen:
    def __init__(self, im, reader):
        if im is None or im.shape not in ((720, 1280, 3), (1080, 1920, 3)):
            raise ValueError("Đặt LDPlayer nằm ngang, 1920 × 1080 hoặc 1280 × 720.")
        self.size = (im.shape[1], im.shape[0])
        self.source = im
        self.scores = {}
        self.offsets = {}
        self.details = {}
        if self.size == (1920, 1080):
            im = cv.resize(im, (1280, 720), interpolation=cv.INTER_LINEAR)
        self.im, self.ocr = im, reader
        self.gray = cv.cvtColor(im, cv.COLOR_BGR2GRAY)

    def native(self, point):
        """Scale tap/swipe endpoints, never the swipe duration."""
        if not point:
            return ()
        if len(point) not in (2, 5):
            raise ValueError("Thiếu tọa độ.")
        coords = []
        for i, v in enumerate(point[:4]):
            axis = i % 2
            base = (1280, 720)[axis]
            if type(v) is not int or not 0 <= v < base:
                raise ValueError("Tọa độ ngoài màn hình.")
            coords.append((v * self.size[axis] + base // 2) // base)
        return (*coords, *point[4:])

    def score(self, name):
        if name in self.scores:
            return self.scores[name]
        x, y, w, h, ref = FEATURES[name]
        patch = self.gray[y : y + h, x : x + w]

        def correlate(crop):
            small = cv.resize(crop, ref.shape[::-1], interpolation=cv.INTER_AREA)
            return float(cv.matchTemplate(small, ref, cv.TM_CCOEFF_NORMED)[0, 0])

        score = 0.0
        if abs(cv.mean(ref)[0] - cv.mean(patch)[0]) <= 34:
            score = correlate(patch)
            # Only search a small neighbourhood on a miss. Re-score the original
            # pixels to avoid accepting a bright shape on a dimmed screen.
            if score < 0.92 and (score > 0.25 or name in LOCAL):
                margin = min(9, x, y, 1280 - x - w, 720 - y - h)
                source = self.gray[
                    y - margin : y + h + margin, x - margin : x + w + margin
                ]
                if ref.shape != (h, w):
                    source = cv.resize(
                        source,
                        (
                            ref.shape[1] + 2 * round(margin * ref.shape[1] / w),
                            ref.shape[0] + 2 * round(margin * ref.shape[0] / h),
                        ),
                        interpolation=cv.INTER_AREA,
                    )
                result = cv.matchTemplate(source, ref, cv.TM_CCOEFF_NORMED)
                _, peak, _, (i, j) = cv.minMaxLoc(result)
                if peak > score:
                    left = x + round((i - (result.shape[1] - 1) / 2) * w / ref.shape[1])
                    top = y + round((j - (result.shape[0] - 1) / 2) * h / ref.shape[0])
                    nearby = self.gray[top : top + h, left : left + w]
                    if (
                        nearby.shape == (h, w)
                        and abs(cv.mean(ref)[0] - cv.mean(nearby)[0]) <= 34
                    ):
                        near_score = correlate(nearby)
                        if near_score > score:
                            score = near_score
                            self.offsets[name] = (left - x, top - y)
        self.scores[name] = score
        return score

    def diagnostic(self):
        names = ("done", "mult", "ore", "tune", "suspend", "maxText", "skip", "turn")
        return {**{k: round(self.score(k), 3) for k in names}, **self.details}

    def tune_up(self):
        # Require the Done button, the Ore glyph, and at least two independent
        # landmarks. Some frames have no title during the entry animation.
        if not self.has("done", threshold=0.72):
            return False
        landmarks = sum(self.score(k) > 0.74 for k in ("mult", "suspend", "tune"))
        if self.score("ore") > 0.72:
            return landmarks >= 2
        # Fall back only when all the other controls are clear and the
        # counter still contains the purple gem in its expected location.
        if landmarks < 3:
            return False
        b, g, r = cv.split(self.im[38:71, 1101:1130])
        return bool(np.mean((b > 75) & (r > 45) & (g < 115) & (b > r) & (r > g)) > 0.14)

    def _turn_visible(self):
        if self.has("turn", threshold=0.72):
            return True
        # Bright skill effects change the background behind TURN. Compare
        # just the white strokes, only after verifying the live SKIP button.
        x, y, w, h, ref = FEATURES["turn"]
        patch = self.gray[y : y + h, x : x + w]
        mask = cv.inRange(patch, 201, 255)
        strokes = cv.inRange(ref, 201, 255)
        score = float(cv.matchTemplate(mask, strokes, cv.TM_CCOEFF_NORMED)[0, 0])
        self.details["turn_strokes"] = round(score, 3)
        return score > 0.50

    def can_skip(self):
        if not self.has("skip", threshold=0.72):
            return False
        dx, dy = self.offsets.get("skip", (0, 0))
        b, g, r = cv.split(self.im[51 + dy : 82 + dy, 1152 + dx : 1250 + dx])
        return (
            np.mean((b > 145) & (g > 90) & (r < 85)) > 0.40
            and np.mean((r > 195) & (g > 195) & (b > 195)) > 0.025
            and self._turn_visible()
        )

    def achievements_unlocked(self):
        # Reject ordinary menus before invoking OCR. The heading and the
        # single bottom button must both belong to this specific dialog.
        header = cv.inRange(self.im[32:92, 310:960], (175, 100, 0), (255, 240, 120))
        if cv.countNonZero(header) < header.size * 0.62:
            return False
        if (
            self.gray[627:670, 550:730].mean() < 192
            or self.gray[180:585, 315:960].mean() < 182
            or self.gray[140:600, :278].mean() > 110
            or self.gray[140:600, 1000:].mean() > 110
        ):
            return False
        heading = self.ocr.read(255 - self.im[39:82, 430:847], scale=2)
        if "".join(heading.lower().split()) != "achievementsunlocked":
            return False
        button = self.ocr.read(self.im[630:667, 580:699], scale=2)
        return button.strip().lower() == "close"

    def lobby_area(self):
        # The leading zeroes on this display are pale grey.
        mask = (self.gray[209:307, 885:1171] < 110).astype(np.uint8)
        count = sum(
            1
            for _, _, w, h, n in cv.connectedComponentsWithStats(mask)[2][1:]
            if h >= 60 and n > 500 and w >= 15
        )
        if not 1 <= count <= 3:
            return None
        if count == 2 and self.score("area5") > 0.88:
            for digit in (0, 1):
                if self.score("area" + str(digit)) > 0.88:
                    return 50 + digit
        value = self.ocr.number(255 - mask * 255)
        if value and value <= 200 and len(str(value)) == count:
            return value
        return None

    def has(self, *names, threshold=0.78):
        return all(self.score(k) > threshold for k in names)

    def find(self, name, box):
        x, y, w, h = box
        ref = FEATURES[name][-1]
        result = cv.matchTemplate(
            self.gray[y : y + h, x : x + w], ref, cv.TM_CCOEFF_NORMED
        )
        _, score, _, (dx, dy) = cv.minMaxLoc(result)
        return score, x + dx + ref.shape[1] // 2, y + dy + ref.shape[0] // 2

    def area_rows(self):
        # Detect fully visible baselines. Multiple rows must agree on numbering.
        mask = self.gray[168:605, 369:502] < 128
        ys = np.where(mask.sum(axis=1) > 3)[0] + 168
        groups = np.split(ys, np.where(np.diff(ys) > 1)[0] + 1)
        rows = []
        for g in groups:
            if not 15 <= len(g) <= 25 or g[0] <= 169 or g[-1] >= 603:
                continue
            y = int((g[0] + g[-1]) // 2)
            patch = self.gray[g[0] - 5 : g[-1] + 6, 431:501]
            value, _ = digits(patch, 144, 20)
            if value is None:
                text = self.ocr.read(patch, chars="0123456789", scale=2)
                value = int(text) if text.isdigit() else None
            rows.append((y, value))
        if len(rows) < 3:
            return []

        def index(y):
            return round((y - rows[0][0]) / 74.7)

        votes = Counter(v + index(y) for y, v in rows if v and v <= 200)
        if not votes:
            return []
        first, count = votes.most_common(1)[0]
        if count < max(2, len(rows) // 2 + 1):
            return []
        return [(first - index(y), y) for y, _ in rows if 1 <= first - index(y) <= 200]

    def selected_area(self, y):
        b, g, r = cv.split(self.im[y - 39 : y + 40, 342:370])
        # Adjacent rows are only ~75 pixels apart. A single cyan edge
        # can belong to the row above or below the requested one.
        cyan = (b > 175) & (g > 160) & (r < 166)
        return (
            np.count_nonzero(cyan) > 25
            and np.count_nonzero(cyan[:28]) >= 5
            and np.count_nonzero(cyan[-28:]) >= 5
        )

    def prepared_area(self):
        s = self.ocr.read(255 - self.im[145:179, 710:920])
        m = re.search(r"area\s*(\d+)", s, re.IGNORECASE)
        return int(m[1]) if m else None

    def route(self):
        # Only the column marked by the blue SELECT badge is actionable.
        score, x, y = self.find("select", (359, 120, 510, 415))
        if score < 0.68:
            return [], None
        options = []
        for row in (163, 325, 487):
            box = (x - 119, row - 87, 225, 42)
            matches = [
                (self.find(k, box)[0], k)
                for k in ("battle", "risky", "event", "rest", "boss", "shop", "help")
            ]
            confidence, kind = max(matches)
            stripe = self.gray[row - 81 : row - 56, x - 110 : x - 44]
            if np.count_nonzero(stripe > 212) < 250:
                continue
            # A clear "Battle" suffix can score higher than the entire
            # "Boss Battle" or "Risky Battle" label. Resolve the prefix first.
            if kind == "battle":
                long_labels = sorted(
                    (v, k) for v, k in matches if k in ("boss", "risky")
                )
                if (
                    long_labels[-1][0] > 0.74
                    and long_labels[-1][0] - long_labels[0][0] > 0.06
                ):
                    confidence, kind = long_labels[-1]
                elif long_labels[-1][0] > 0.46:
                    prefix = self.ocr.read(
                        self.im[row - 84 : row - 53, x - 110 : x + 85], scale=2
                    ).lower()
                    if "boss" in prefix:
                        kind = "boss"
                    elif "risky" in prefix:
                        kind = "risky"
            if confidence < 0.70:
                # Unknown was not visible in the reference run. Read the label.
                text = self.ocr.read(
                    self.im[row - 81 : row - 55, x - 110 : x + 79]
                ).lower()
                if "unk" not in text and "???" not in text:
                    continue
                kind = "unknown"
            options.append((kind, x, row))
        return options, y

    def relics(self):
        out = []
        for x in (130, 490, 850):
            title = self.ocr.read(self.im[144:171, x + 28 : x + 257])
            if not title.strip():
                title = self.ocr.read(
                    self.gray[143:172, x + 24 : x + 264], mode=13, scale=2
                )
            desc = self.ocr.read(255 - self.im[326:511, x + 4 : x + 294], 6, scale=2)
            out.append((title, desc))
        return out

    def relic_popup(self):
        """Recognize the reward overlay even when resuming mid-Event."""
        # An X alone is shared with many dialogs. Find both white diagonals
        # inside the dark top-right corner, then require the banner and cards.
        corner = self.gray[18:68, 1212:1262]
        if cv.countNonZero(cv.inRange(corner, 205, 255)) < 175:
            return False
        y, x = np.indices((32, 32))
        cross = (np.abs(np.abs(x - 15.5) - np.abs(y - 15.5)) <= 4).astype(np.uint8)
        target = (corner > 205).astype(np.uint8)
        confidence = cv.minMaxLoc(cv.matchTemplate(target, cross, cv.TM_CCOEFF_NORMED))[
            1
        ]
        if confidence < 0.72 or np.mean(corner < 100) < 0.60:
            return False
        # A cyan strip behind two runs of white text, with light square
        # reward icons below. Neither a confirmation nor a shop may qualify.
        band = self.im[259:319, 471:810]
        blue = cv.inRange(band, (164, 87, 0), (255, 230, 135))
        if cv.countNonZero(blue) < blue.size * 0.33:
            return False
        if np.mean(self.gray[355:465, 500:780] > 190) < 0.16:
            return False
        title = cv.inRange(self.im[262:317, 450:830], (202, 207, 191), (255, 255, 255))
        rows, cols = np.where(title > 0)
        if not 2200 <= len(cols) <= 8600:
            return False
        width = int(cols.max() - cols.min() + 1)
        height = int(rows.max() - rows.min() + 1)
        if not (305 <= width <= 362 and 22 <= height <= 39):
            return False
        # Prefer an explicit reading. The squared game font may merge
        # letters, so also check the 5/8-letter spacing of RELIC OBTAINED.
        text = self.ocr.read(
            255 - title, mode=7, chars="ABCDEFGHIJKLMNOPQRSTUVWXYZ", scale=2
        )
        title_text = "".join(text.upper().split())
        if title_text == "RELICOBTAINED":
            return True
        if title_text and "RELIC" not in title_text and "OBTAINED" not in title_text:
            return False
        ink = (title[:, cols.min() : cols.max() + 1] > 0).sum(axis=0) > 2
        blanks = np.flatnonzero(~ink)
        gaps = np.split(blanks, np.flatnonzero(np.diff(blanks) > 1) + 1)
        return (
            ink.mean() > 0.73
            and any(
                7 <= len(gap) <= 23 and 0.33 < gap.mean() / width < 0.41 for gap in gaps
            )
            and not any(len(gap) > 23 for gap in gaps)
        )

    def event(self):
        # A cyan heading over black text and a stack of pale option buttons.
        b, g, r = cv.split(self.im[80:245, 620:1230])
        bars = np.where(((b > 195) & (g > 104) & (r < 92)).sum(axis=1) > 460)[0]
        if len(bars) < 22 or np.mean(self.gray[250:370, 655:1200] < 60) < 0.48:
            return None
        if self.has("eventNext"):
            # The button behind RELIC OBTAINED is dim and not actionable.
            pink = cv.inRange(
                self.im[653:682, 1060:1240], (74, 15, 195), (220, 150, 255)
            )
            return (1153, 667) if cv.countNonZero(pink) > pink.size * 0.38 else None
        a = self.gray[280:648, 659:1190]
        bright = np.where((a > 135).sum(axis=1) > 427)[0]
        for group in np.split(bright, np.where(np.diff(bright) > 3)[0] + 1):
            if 26 <= len(group) <= 80:
                return 910, int((group[0] + group[-1]) // 2 + 280)
        return None

    def total(self):
        digits = np.where(self.im[352:410, 570:780, 2] < 170, 255, 0).astype("uint8")
        return self.ocr.number(digits)

    def ore(self):
        # Tie the crop to the gem so the numeric reader never sees the
        # curved right edge of the counter as an extra digit.
        self.score("ore")
        dx, dy = self.offsets.get("ore", (0, 0))
        left, top = 1149 + dx, 41 + dy
        right, bottom = 1254 + dx, 71 + dy
        patch = self.gray[top:bottom, left:right]
        value, count = digits(patch, 125, 16)
        self.details["balance_reader"] = "digits"
        if value is None and 0 < count <= 6:
            # Anti-aliased 5s can look like 8s. Vary the ink threshold,
            # but never accept a retry which dropped or added a digit.
            votes = [
                v
                for level in (110, 135)
                for v, n in [digits(patch, level, 16)]
                if v is not None and n == count
            ]
            if len(votes) == 2 and votes[0] == votes[1]:
                value = votes[0]
        if value is None and count:
            # OCR the original native-resolution data, then retry on a mask.
            scale = self.size[0] / 1280
            original = self.source[
                round(top * scale) : round(bottom * scale),
                round(left * scale) : round(right * scale),
            ]
            self.details["balance_reader"] = "OCR"
            value = self.ocr.number(original)
            if value is None or len(str(value)) != count:
                value = self.ocr.number((patch >= 125).astype(np.uint8) * 255)
        if value is None or len(str(value)) != count or count > 6:
            return None
        # A narrow 1 misread as 0 must never cause an early exit.
        if value == 0 and (
            not self._zero_shape(patch) or any(self.button(i) for i in range(6))
        ):
            return None
        self.details["ore_remaining"] = value
        return value

    @staticmethod
    def _zero_shape(patch):
        contours, tree = cv.findContours(
            (patch < 125).astype(np.uint8), cv.RETR_CCOMP, cv.CHAIN_APPROX_SIMPLE
        )
        return (
            tree is not None
            and sum(
                t[3] >= 0 and cv.contourArea(c) > 15 for c, t in zip(contours, tree[0])
            )
            == 1
        )

    def multiplier_ready(self):
        return self.score("maxText") > 0.77

    def tab(self, coords):
        scores = []
        for x, y in coords:
            b, g, r = cv.split(self.im[y - 12 : y + 12, x - 62 : x + 62])
            scores.append(np.mean((r < 85) & (b > 210) & (g > 81)))
        if sum(x > 0.30 for x in scores) != 1:
            return None
        return int(np.argmax(scores))

    def button(self, slot):
        state, point = self.item_state(slot)
        return point if state == "active" else None

    def item_state(self, slot):
        x, y = 594 + slot % 2 * 522, 233 + slot // 2 * 132
        b, g, r = cv.split(self.im[y - 23 : y - 2, x - 82 : x + 82])
        if np.mean((r > 210) & (g > 70) & (g < 162) & (b < 68)) > 0.53:
            return "LvMAX", None
        if np.mean((b > 125) & (g > 110) & (r < 55)) > 0.60:
            return "unavailable", None
        cost, cx, cy = self.find("cost", (x - 111, y - 12, 76, 58))
        if cost < 0.63:
            return "unknown", None
        brightness = int(self.im[cy - 10 : cy + 11, cx - 10 : cx + 11, 0].max())
        if (
            brightness < 145
            and np.mean((r < 145) & (g < 72) & (b < 105) & (r > 54)) > 0.55
        ):
            return "disabled", None
        if brightness < 153:
            return "unknown", None
        pink = np.mean((r > 200) & (g < 112) & (b > 81)) > 0.45
        white = np.mean((r > 185) & (g > 185) & (b > 185)) > 0.45
        if not (pink or white):
            return "unknown", None
        label = "buy" if pink else "use"
        match = self.find(label, (x - 62, y - 39, 124, 50))[0]
        if match < 0.70:
            # Tesseract fallback for glyphs rendered at a different density.
            patch = self.gray[y - 32 : y + 2, x - 76 : x + 76]
            text = (
                self.ocr.read(255 - patch if pink else patch, scale=2).strip().lower()
            )
            if text not in (("max", "purchase") if pink else ("use",)):
                return "unknown", None
        return "active", (x, y)

    def discard_warning(self):
        _b, g, r = cv.split(self.im[529:560, 661:835])
        if np.mean((r > 200) & (g < 150)) < 0.54:
            return False
        line = self.ocr.read(self.im[317:359, 392:891], scale=2).lower()
        note = self.ocr.read(self.im[379:419, 389:892], scale=2).lower()
        return (
            "quit" in line
            and "ore" in line
            and "remaining" in line
            and "not be carried" in note
            and "next dive" in note
        )

    def retry_network(self):
        # Only a single unambiguous Retry button on a connection error.
        box = self.gray[230:470, 360:920]
        if cv.mean(box)[0] < 165 or np.count_nonzero(box < 120) < 100:
            return None
        body = self.ocr.read(self.im[232:460, 342:938], 6, scale=1).lower()
        if not re.search(
            "network error|connection failed|connection error|failed to connect", body
        ):
            return None
        for x in (640, 752):
            if (
                self.ocr.read(255 - self.im[523:569, x - 92 : x + 92], scale=2).lower()
                == "retry"
            ):
                return x, 546
