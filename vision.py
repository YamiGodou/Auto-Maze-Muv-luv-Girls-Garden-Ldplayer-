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
for name, (x, y, w, h, n, data) in json.loads(
    (ROOT / "features.json").read_text()
).items():
    pixels = np.frombuffer(zlib.decompress(base64.b64decode(data)), np.uint8).reshape(
        -1, n
    )
    FEATURES[name] = (x, y, w, h, pixels * 8 + 4)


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
        if self.size == (1920, 1080):
            im = cv.resize(im, (1280, 720), interpolation=cv.INTER_AREA)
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
        x, y, w, h, ref = FEATURES[name]
        patch = cv.resize(
            self.gray[y : y + h, x : x + w],
            ref.shape[::-1],
            interpolation=cv.INTER_AREA,
        )
        if abs(float(ref.mean()) - patch.mean()) > 34:
            return 0
        return float(cv.matchTemplate(patch, ref, cv.TM_CCOEFF_NORMED)[0, 0])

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
            digits = self.ocr.read(
                self.im[g[0] - 5 : g[-1] + 6, 431:501], chars="0123456789", scale=2
            )
            value = int(digits) if digits.isdigit() else None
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
        return np.count_nonzero((b > 175) & (g > 160) & (r < 166)) > 25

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
            desc = self.ocr.read(255 - self.im[326:511, x + 4 : x + 294], 6, scale=2)
            out.append((title, desc))
        return out

    def event(self):
        # A cyan heading over black text and a stack of pale option buttons.
        b, g, r = cv.split(self.im[80:245, 620:1230])
        bars = np.where(((b > 195) & (g > 104) & (r < 92)).sum(axis=1) > 460)[0]
        if len(bars) < 22 or np.mean(self.gray[250:370, 655:1200] < 60) < 0.48:
            return None
        if self.has("eventNext"):
            return 1153, 667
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
        patch = self.gray[40:69, 1153:1258]
        if np.sum(patch < 125) < 8:
            return None
        xx = np.where(patch < 125)[1]
        if xx.min() >= 81 and xx.max() - xx.min() < 6:
            return 1
        if (
            xx.min() >= 81
            and np.count_nonzero(patch < 125) > 65
            and self.has("mult", "done")
        ):
            # The single zero has a hole and every button is disabled.
            _contours, tree = cv.findContours(
                (patch < 135).astype("uint8"), cv.RETR_CCOMP, cv.CHAIN_APPROX_SIMPLE
            )
            if (
                tree is not None
                and any(t[3] >= 0 for t in tree[0])
                and not any(self.button(i) for i in range(6))
            ):
                return 0
        return self.ocr.number(self.im[37:73, 1150:1260])

    def tab(self, coords):
        scores = []
        for x, y in coords:
            b, g, r = cv.split(self.im[y - 12 : y + 12, x - 62 : x + 62])
            scores.append(np.mean((r < 85) & (b > 210) & (g > 81)))
        return int(np.argmax(scores)) if max(scores) > 0.23 else None

    def button(self, slot):
        dx, dy = slot % 2 * 522, slot // 2 * 132
        x, y = 594 + dx, 233 + dy
        # Require Ore glyph and a live Max or Use label. Avoid dimmed daily slots.
        cost, cx, cy = self.find("cost", (x - 104, y - 8, 61, 51))
        if cost < 0.69 or self.im[cy - 10 : cy + 11, cx - 10 : cx + 10, 0].max() < 153:
            return None
        label = max(self.find(k, (x - 60, y - 39, 120, 46))[0] for k in ("buy", "use"))
        if label < 0.72:
            return None
        b, g, r = self.im[y - 14, x - 48]
        if not (r > 195 and (g < 105 or b > 195)):
            return None
        return (x, y)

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
        if self.gray[230:470, 360:920].mean() < 165:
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
