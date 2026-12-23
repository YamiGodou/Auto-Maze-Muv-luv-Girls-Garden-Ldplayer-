"""Read an English Maze Dive screen using 1280x720 reference coordinates. No Android input here."""

import base64
import json
import re
import zlib
from time import perf_counter
from collections import Counter
from pathlib import Path

import cv2 as cv
import numpy as np
import tesserocr

from smart import EVENT_EXITS, State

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
def digit_model(name):
    samples = json.loads((ROOT / name).read_text("utf-8"))
    labels = np.array([d for d, _, _ in samples])
    aspect = np.array([a for _, a, _ in samples])
    data = b"".join(bytes.fromhex(bits) for _, _, bits in samples)
    masks = np.unpackbits(np.frombuffer(data, np.uint8)).reshape(-1, 192)
    return labels, aspect, masks


_LABELS, _ASPECT, _BITMAPS = digit_model("digits.json")
_AREA_LABELS, _AREA_ASPECT, _AREA_MASKS = digit_model("area_digits.json")


def area_glyphs(mask):
    """Match each dark lobby glyph. Reject clipped, merged or ambiguous runs."""
    components = cv.connectedComponentsWithStats(mask)[2][1:]
    boxes = sorted((x, y, w, h) for x, y, w, h, n in components if n >= 80)
    if not boxes:
        return None
    text = ""
    strong = True
    for x, y, w, h in boxes:
        if (
            x == 0
            or y == 0
            or x + w >= mask.shape[1]
            or y + h >= mask.shape[0]
            or h < 40
            or not 0.30 <= w / h <= 1.20
            or abs(y - boxes[0][1]) > 5
            or abs(h - boxes[0][3]) > 6
        ):
            return None
        glyph = cv.resize(
            mask[y : y + h, x : x + w] * 255, (12, 16), interpolation=cv.INTER_AREA
        )
        distance = np.count_nonzero(_AREA_MASKS != (glyph.ravel() > 127), axis=1)
        distance = distance + 0.45 * np.abs(_AREA_ASPECT - round(100 * w / h))
        best, other = distance.argsort()[:2]
        gap = distance[other] - distance[best]
        if distance[best] > 25 or gap < 4:
            return None
        strong = strong and distance[best] <= 15 and gap >= 7
        text += str(_AREA_LABELS[best])
    if text.startswith("0"):
        return None
    return int(text), strong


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


# Nearest-centroid model fitted to 4 cropped English title masks.
# 32 x 6 area averages per class, no background, account or reward pixels.
_TITLE_MEANS = tuple(
    np.frombuffer(base64.b64decode(data), np.uint8).reshape(6, 32)
    for data in (
        "8/Fs+uNlAAJu6+0bOerKg+115vtz7uhwlQpu1fqY/+GfXJ5yLXwADJx2LwZkVJ52Q4g4oU5xjpSqUYCaO2lioZhOn7pUfQASpkAAAGYXfYminQZ/PmeGm4uahcSPXid9//+DulJ9ABKnQAAAZhd9hYmWBn8+//+cfZ2Sx45eJ32EoEpyJIpDHpxzIgNhUJ12QIsFfT5Jbpx9ULGdQGVkn3dOdv/pof+ndfX8Hjv30Y7/lQBhODdZgnoLmuf/nv/q",
        "+v/wQP//xJsAAAKErv//YQCGFQAAof//TNb/9Vv///+dIIFehyAZpQAAA6KwICAKAIsaAACpIE92ryBXMCK4IKowi2bapy6lAAADoqUAAAAAixoAAJUAMHXXj4sMAKUA+fXrTMOPLqUAAAOipQAAAACLGgAAngAwdWePvjoApQCXJLs6mVA6p1BQKqKzUFAOAIthUCyhUHFyjVCZOgClAHAAkEfr/7mN//p3epvPz04Acc/PjpHPzzmxz88gAIYA",
    )
)


def hybrid_title(ink):
    """Correlation to learned class means. Abstain on weak or ambiguous matches."""
    tile = cv.resize(ink, (32, 6), interpolation=cv.INTER_AREA)
    scores = [
        float(cv.matchTemplate(tile, ref, cv.TM_CCOEFF_NORMED)[0, 0])
        for ref in _TITLE_MEANS
    ]
    if max(scores) < 0.90 or abs(scores[0] - scores[1]) < 0.25:
        return None
    return ("RELICOBTAINED", "RELICLOST")[int(scores[1] > scores[0])]


# One-class TURN centroid from 22 active Battle/Boss Battle captures.
_TURN_MEAN = np.frombuffer(
    base64.b64decode(
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAJksq9d3YIAEg3sbKrnEKWBBFdAAIIdUEApgwAZU3CLCvAWbWLHJoBAAh1QQCmDABlTeOk63dZWW64mgUAAFEvAFuoqqsofwAwdkE6AG9UAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
    ),
    np.uint8,
).reshape(6, 20)


# Three aligned captures per label. Require both a clear class margin
# and an exact OCR read on a separate binarization.
_BUTTON_MEANS = {
    name: np.frombuffer(base64.b64decode(data), np.uint8).reshape(6, 24)
    for name, data in {
        "leave": "+fr59uXy9vX19vXz8/Px8fHt7O/t7O7q+vr5+orj9/bv9Pbx8fPw8fDt6fDu7O3s+vr6+ILc+cSNh9OTd8OWubSLibjx8O3t+vr5+YDS942TmcCTac98dc9nnLTx8O/t+vr5+ZR4jcqSmMeKgcCvkPOYlsPv8PDu+vr6+vXz9Pf2+fn29vf39vf18/Tx8PDu",
        "status": "9PP18/T19vT39vP29Pb29vTz9vf29vX16MS73d3V0d3p297r6+nj7Orp6+vs7Ozs1Zi40aGOsKewiZGwuripqarT1tDO3uPk0LmmpKmpn4SLmJ6TjZOfmn24wsK8y9nazKqmwL+eoZmosqCrl6CyqJi1xsXDztfY39/e3t/f3d3c3N7e39/e3t/f4ODh4uTn",
        "next": "aWptb3JzdHR0dHV1dnd3eHl6e3t8fn9/dHJyVyNhajZ0d3h5e3p8fX5abYGDg4SFdXV1TxQhYiB2Ujw+bkhmRmQaMn+HiIiJeHl6UDA1LBxoGEMxU2wMQ4YtWYmKioqKfX1/WDp6Ixt6MkJAZzpFJXI/NoCKioqJgoODgX2HgXyIiIGDh4CKhISFeYeLioqK",
    }.items()
}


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
        self.hybrid_stats = None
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
        if score > 0.50:
            return True
        # Bright effects and small shifts can defeat both fixed-position checks.
        # Require a stroke match and independent low-resolution class agreement.
        return self._hybrid("turn", self._turn_retry, x, y, h, w, strokes)

    def _hybrid(self, kind, classify, *args):
        if self.hybrid_stats is not None and not self.details.get("hybrid_attempt"):
            self.hybrid_stats["uncertain_frames"] += 1
            self.details["hybrid_attempt"] = True
        start = perf_counter()
        accepted = classify(*args)
        if self.hybrid_stats is not None:
            self.hybrid_stats[kind] += 1
            self.hybrid_stats["accepted"] += int(accepted)
            self.hybrid_stats["ms"] += (perf_counter() - start) * 1000
        return accepted

    def _turn_retry(self, x, y, h, w, strokes):
        around = cv.inRange(self.gray[y - 8 : y + h + 8, x - 8 : x + w + 8], 201, 255)
        _, peak, _, (i, j) = cv.minMaxLoc(
            cv.matchTemplate(around, strokes, cv.TM_CCOEFF_NORMED)
        )
        if peak < 0.62:
            return False
        tile = cv.resize(
            around[j : j + h, i : i + w], (20, 6), interpolation=cv.INTER_AREA
        )
        confidence = float(
            cv.matchTemplate(tile, _TURN_MEAN, cv.TM_CCOEFF_NORMED)[0, 0]
        )
        self.details["turn_hybrid"] = round(confidence, 3)
        return confidence >= 0.84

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
        if not heading.strip():
            heading = self.ocr.read(255 - self.gray[39:82, 430:847], mode=13, scale=3)
        if "".join(heading.lower().split()) != "achievementsunlocked":
            return False
        button = self.ocr.read(self.im[630:667, 580:699], scale=2)
        if not button.strip():
            button = self.ocr.read(self.gray[630:667, 580:699], mode=13, scale=3)
        return button.strip().lower() == "close"

    def lobby_area(self):
        # Ignore pale padding zeros. This font differs from the list and Ore.
        patch = self.gray[209:307, 885:1171]
        mask = (patch < 110).astype(np.uint8)
        a = area_glyphs(mask)
        b = area_glyphs((patch < 95).astype(np.uint8))
        if not a or not b or a[0] != b[0]:
            self.details["area_reader"] = "uncertain"
            return None
        if a[1] and b[1]:
            self.details["area_reader"] = "digits"
            return a[0]
        # Whole-number OCR alone can turn 070 into 10. Only use it as a vote.
        agree = self.ocr.number(255 - mask * 255) == a[0]
        self.details["area_reader"] = "digits+OCR" if agree else "conflict"
        return a[0] if agree else None

    def has(self, *names, threshold=0.78):
        return all(self.score(k) > threshold for k in names)

    def hybrid_button(self, label, name):
        return self._hybrid("button", self._button_retry, label, name)

    def _button_retry(self, label, name):
        tile = cv.resize(label, (24, 6), interpolation=cv.INTER_AREA)
        scores = {
            k: float(cv.matchTemplate(tile, ref, cv.TM_CCOEFF_NORMED)[0, 0])
            for k, ref in _BUTTON_MEANS.items()
        }
        if (
            scores[name] < 0.90
            or scores[name] - max(v for k, v in scores.items() if k != name) < 0.16
        ):
            return False
        binary = cv.threshold(
            label, 65 if name == "next" else 137, 255, cv.THRESH_BINARY
        )[1]
        text = self.ocr.read(
            binary, 7, "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"
        )
        if text.strip().lower() != name:
            return False
        self.details["hybrid_button"] = name
        return True

    def maze_exit(self, *, rescue=False):
        """Identify the panel independently of the shared Status / Leave footer."""
        g = self.gray
        # Cheap rejection on unrelated frames. Anchor both labels to the
        # bright button, so small layout shifts do not change its identity.
        if not rescue and cv.mean(g[659:680, 1070:1225])[0] < 175:
            return None
        top, left = (546, 980) if rescue else (620, 1020)
        mask = cv.inRange(g[top:718, left:1280], 186, 255)
        boxes = [
            (int(x + w // 2) + left, int(y + h // 2) + top)
            for x, y, w, h, area in cv.connectedComponentsWithStats(mask)[2][1:]
            if 175 <= w <= 224 and 38 <= h <= 58 and area > 0.72 * w * h
        ]
        if len(boxes) != 1:
            return None
        cx, cy = boxes[0]
        dx, dy = cx - 1150, cy - 669
        if not (-32 <= dx <= 20 and -85 <= dy <= 16) or (
            not rescue and (abs(dx) > 20 or abs(dy) > 16)
        ):
            return None

        def bright(x, y, w, h):
            roi = g[y + dy : y + dy + h, x + dx : x + dx + w]
            return (
                cv.countNonZero(cv.threshold(roi, 190, 255, cv.THRESH_BINARY)[1])
                / roi.size
            )

        if bright(890, 656, 130, 29) < 0.50:
            return None
        left = bright(330, 145, 430, 320)
        right = bright(800, 145, 426, 320)
        bubble = bright(35, 490, 245, 50)
        if min(left, right) > 0.38:
            if bubble > 0.55 and bright(40, 215, 220, 226) < 0.07:
                panel = "shop"
            elif bubble < 0.15 and bright(40, 215, 220, 226) > 0.10:
                panel = "support_list"
            else:
                return None
        elif (
            max(left, right) < 0.29
            and bubble < 0.15
            and bright(535, 165, 540, 50) > 0.035
            and bright(360, 652, 445, 29) > 0.035
        ):
            panel = "support"
        else:
            return None

        # Fast path uses the original templates, aligned to this frame.
        # OCR is limited to two labels on a plausible, undimmed panel.
        for name, threshold, start, end in (
            ("leave", 0.78, 1090, 1210),
            ("status", 0.42, 921, 1014),
        ):
            x, y, w, h, ref = FEATURES[name]
            crop = g[y + dy : y + dy + h, x + dx : x + dx + w]
            small = cv.resize(crop, ref.shape[::-1], interpolation=cv.INTER_AREA)
            if (
                not rescue
                and cv.matchTemplate(small, ref, cv.TM_CCOEFF_NORMED)[0, 0] > threshold
            ):
                continue
            label = g[cy - 15 : cy + 16, start + dx : end + dx]
            if self.ocr.read(label).strip().lower() != name and not self.hybrid_button(
                label, name
            ):
                return None
        self.details["exit_panel"] = panel
        return panel, (cx, cy + 1)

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
            patch = self.gray[g[0] - 5 : g[-1] + 6, 431:600]
            value, _ = digits(patch, 144, 20)
            if value is None:
                text = self.ocr.read(patch, chars="0123456789", scale=2)
                value = int(text) if text.isdigit() else None
            rows.append((y, value))
        if len(rows) < 3:
            return []

        def index(y):
            return round((y - rows[0][0]) / 74.7)

        votes = Counter(v + index(y) for y, v in rows if v and v > 0)
        if not votes:
            return []
        first, count = votes.most_common(1)[0]
        if count < max(2, len(rows) // 2 + 1):
            return []
        return [(first - index(y), y) for y, _ in rows if first > index(y)]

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

    def auto_dialog(self):
        """Require a dimmed Quest Preparation plus the specific formation dialog."""
        if not 55 < self.gray[15:50, 108:308].mean() < 130:
            return False
        for name in ("prep", "explore"):
            x, y, w, h, ref = FEATURES[name]
            crop = self.gray[y : y + h, x : x + w]
            if not 0.25 < crop.mean() / ref.mean() < 0.62:
                return False
            thumb = cv.resize(crop, ref.shape[::-1], interpolation=cv.INTER_AREA)
            if cv.matchTemplate(thumb, ref, cv.TM_CCOEFF_NORMED)[0, 0] < 0.76:
                return False
        self.details["auto_check"] = "panel"
        header = cv.inRange(self.im[136:192, 310:968], (165, 85, 0), (255, 220, 135))
        if (
            cv.countNonZero(header) < header.size * 0.55
            or self.gray[636:677, 227:357].mean() > 115
        ):
            return False
        for key, crop, label in (
            ("title", self.gray[242:293, 392:793], "selectautoformationtype"),
            ("options", self.gray[416:454, 435:847], "attackdefensebalance"),
            ("cancel", self.gray[526:568, 573:708], "cancel"),
        ):
            self.details["auto_check"] = key
            if re.sub("[^a-z]", "", self.ocr.read(crop).lower()) != label:
                return False
        self.details["auto_check"] = "matched"
        return True

    def team_sample(self, visible_only=False):
        # Compare per-slot features in RAM. The dialog hides the middle slots.
        boxes = [(65, 425, 232, 504), (992, 463, 1090, 526), (992, 547, 1090, 604)]
        if not visible_only:
            boxes.extend(
                (x, y, x + 158, y + 76) for y in (425, 528) for x in (65, 271, 477)
            )
            boxes.extend(
                (x, y, x + 120, y + 60) for y in (462, 547) for x in (677, 823, 970)
            )
        return tuple(
            cv.resize(self.gray[y:v, x:u], (24, 12), interpolation=cv.INTER_AREA)
            for x, y, u, v in boxes
        )

    def team_matches(self, previous):
        current = self.team_sample()
        for old, new in zip(previous, current):
            if cv.matchTemplate(new, old, cv.TM_CCOEFF_NORMED)[0, 0] < 0.80:
                return False
        return True

    def game_home_visible(self):
        # Bright white house with blue door and outline in the game header.
        roof = self.im[14:56, 1064:1113]
        blue = cv.inRange(roof, (185, 75, 0), (255, 205, 110))
        white = cv.inRange(roof, (220, 220, 220), (255, 255, 255))
        return (
            np.mean(white[18:24, 13:37]) > 210
            and np.mean(blue[27:32, 23:26]) > 175
            and np.mean(blue[34:39, 8:40]) > 105
        )

    def prepared_area(self):
        s = self.ocr.read(255 - self.im[145:179, 710:920])
        m = re.fullmatch(r"area\s*([0-9]+)", s.strip(), re.IGNORECASE)
        return (int(m[1]) or None) if m else None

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

    def selected_route_ready(self, selected):
        """Only confirm the current selection, never infer another selectable tile."""
        score, x, y = self.find("select", (359, 120, 510, 415))
        if (
            score < 0.85
            or y != selected
            or min(abs(y - row) for row in (163, 325, 487)) > 10
        ):
            return False
        stripe = self.gray[y - 81 : y - 56, x - 110 : x - 44]
        pink = cv.inRange(self.im[640:676, 1070:1250], (74, 15, 195), (220, 150, 255))
        return (
            self.has("route", "routeBtn")
            and np.count_nonzero(stripe > 212) >= 250
            and cv.countNonZero(pink) > pink.size * 0.38
        )

    def map_state(self):
        """D2, only on confirmed SELECT ROUTE. Never use the preview reward."""
        bars = []
        for x in (299, 402, 506, 609, 712):
            b, g, r = np.median(self.im[679:683, x : x + 64], axis=0).T
            filled = (g > 177) & (r < 140)
            empty = (g < 95) & (r < 75) & (b > 40) & (b < 115)
            n = int(filled.sum())
            if (
                (~filled & ~empty).sum() > 2
                or not filled[1:n].all()
                or not empty[n + 2 :].all()
            ):
                break
            bars.append(round(100 * n / 64))
        hp = min(bars) if len(bars) == 5 else None
        patch = self.gray[40:73, 1042:1158]
        ore, count = digits(patch, 125, 16)
        if ore is not None and (
            len(str(ore)) != count
            or count > 6
            or digits(patch, 135, 16) != (ore, count)
        ):
            ore = None
        progress = None
        crop = self.gray[22:59, 130:249]
        components = cv.connectedComponentsWithStats((crop > 224).astype("uint8"))[2][
            1:
        ]
        symbols = sum(17 <= height <= 33 for _, _, _, height, _ in components)
        for image in (255 - crop, (crop < 224).astype("uint8") * 255):
            m = re.fullmatch(
                r"([0-9]{1,3})/([1-9][0-9]{0,2})",
                self.ocr.read(image, chars="0123456789/"),
            )
            if m and len(m[0]) == symbols and int(m[1]) < int(m[2]):
                progress = int(m[1]), int(m[2])
                break
        return State(hp, progress, ore)

    def event_options(self, *, rescue=False):
        """Only read actual bright buttons, downstream of the overlay and Next guards."""
        if self.details.get("event_check") not in ("option", "button"):
            return "", {}
        end = self.details["event_header"]
        title = self.ocr.read(
            255 - self.gray[end - 38 : end - 1, 604:744],
            chars="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz ",
        )
        top = max(220, end + 30) if rescue else 280
        buttons = self.gray[top : 700 if rescue else 648, 659:1190]
        lines = np.where((buttons > 135).sum(axis=1) > (320 if rescue else 427))[0]
        groups = [
            g
            for g in np.split(lines, np.where(np.diff(lines) > 3)[0] + 1)
            if len(g) > 8
        ]
        self.details["event_rows"] = len(groups)
        if not (1 <= len(groups) <= 4 if rescue else 2 <= len(groups) <= 3):
            return "", {}
        positions = {}
        for g in groups:
            y = int((g[0] + g[-1]) // 2 + top)
            if rescue:
                # Check both cyan borders on the left half of each bright row.
                # A single generic dialog, dim button or cropped row is insufficient.
                if not 31 <= len(g) <= 86:
                    return "", {}
                for edge in (top + g[0], top + g[-1]):
                    strip = self.im[edge - 12 : edge + 13, 635:1010]
                    blue = cv.inRange(strip, (190, 80, 0), (255, 235, 105))
                    if (blue > 0).sum(axis=1).max() < 210:
                        return "", {}
            elif not 26 <= len(g) <= 80:
                return "", {}
            patch = self.gray[y - 16 : y + 17, 611:1235]
            # Read the full row so that a longer phrase cannot pass as Leave.
            mask = np.where(patch < 110, 0, 255).astype("uint8")
            if not rescue:
                caption = " ".join(self.ocr.read(mask, scale=2).lower().split()).lstrip(
                    "| "
                )
            else:
                # Isolate the dark text from the coloured outline and right badge.
                ink = np.where(patch < 134, 0, 255).astype("uint8")
                ink = cv.copyMakeBorder(
                    ink, 8, 8, 10, 10, cv.BORDER_CONSTANT, value=255
                )
                caption = " ".join(self.ocr.read(ink, scale=3).lower().split()).lstrip(
                    "| "
                )
            # Retry blank rows and check short refusal labels against another crop.
            # A longer choice such as "Leave Maze" must not become "Leave".
            if not caption:
                caption = " ".join(
                    self.ocr.read(patch, scale=2).lower().split()
                ).lstrip("| ")
            if caption in EVENT_EXITS:
                second = " ".join(
                    self.ocr.read(self.gray[y - 19 : y + 19, 613:910]).lower().split()
                ).lstrip("| ")
                if second != caption or (mask[:, 130:] == 0).sum() > 12:
                    return "", {}
            # A missing label may still leave one independently verified exit.
            # Preserve the missing row so no partial pair can match a rule.
            if caption in positions:
                return "", {}
            positions[caption] = (910, y)
        return " ".join(title.lower().split()), positions

    def relics(self, *, retry_blank=False):
        out = []
        for x in (130, 490, 850):
            title = self.ocr.read(self.im[144:171, x + 28 : x + 257])
            if not title.strip():
                title = self.ocr.read(
                    self.gray[143:172, x + 24 : x + 264], mode=13, scale=2
                )
            desc = self.ocr.read(255 - self.im[326:511, x + 4 : x + 294], 6, scale=2)
            if retry_blank and not desc.strip() and not title.strip():
                text = self.gray[326:511, x + 4 : x + 294]
                desc = self.ocr.read(
                    cv.threshold(text, 140, 255, cv.THRESH_BINARY_INV)[1], 6, scale=2
                )
            out.append((title, desc))
        return out

    def _card_edges(self, x, y, radius):
        """Compare strips across the border. The icon itself is unrestricted."""
        outer = radius + 12
        tile = self.gray[y - outer : y + outer, x - outer : x + outer]
        if tile.shape != (2 * outer, 2 * outer):
            return 0.0
        edges = []
        for view in (tile, tile.T):
            for side in (view, view[::-1]):
                diff = cv.absdiff(side[:7, 24:-24], side[19:26, 24:-24])
                edges.append(float(np.mean(diff >= 25)))
        return sorted(edges)[1]  # At least three edges.

    def _result_bands(self):
        # Find actual vertical positions. A line of white text can split a
        # colored band into two strips. Keep separate rows for gain + loss.
        center = self.im[135:478, 485:795]
        bands = []
        for loss, low, high in (
            (False, (164, 87, 0), (255, 230, 135)),
            (True, (0, 0, 150), (147, 144, 255)),
        ):
            mask = cv.inRange(center, low, high)
            rows = np.flatnonzero(np.count_nonzero(mask, axis=1) > 55)
            for run in np.split(rows, np.flatnonzero(np.diff(rows) > 34) + 1):
                if len(run) < 20:
                    continue
                top, bottom = int(run[0]), int(run[-1]) + 1
                height = bottom - top
                if 50 <= height <= 88 and np.mean(mask[top:bottom]) >= 95:
                    bands.append((135 + (top + bottom) // 2, height, loss))
        return sorted(bands)

    def _result_row(self, y, height, loss):
        compact = height < 68
        radius, offset = (48, 95) if compact else (63, 122)
        self.details.update(relic_y=y, relic_check="card")
        # A centered row has either a middle card or a pair straddling center.
        dx = radius + 6
        edges = self._card_edges(640, y + offset, radius)
        if edges < 0.50:
            edges = min(
                self._card_edges(x, y + offset, radius) for x in (640 - dx, 640 + dx)
            )
        self.details["relic_edges"] = round(edges, 3)
        if edges < 0.50:
            return False

        self.details["relic_check"] = "title"
        region = self.im[y - height // 2 + 2 : y + height // 2 - 2, 415:865]
        mask = cv.inRange(region, (202, 207, 191), (255, 255, 255))
        x, top, w, h = cv.boundingRect(mask)
        if not (165 <= w <= 420 and 16 <= h <= 46 and abs(x + w / 2 - 225) <= 15):
            return False
        ink = mask[top : top + h, x : x + w]
        light = float(
            np.mean(self.gray[y + offset - 45 : y + offset + 45, 500:780] > 190)
        )
        self.details["relic_light"] = round(light, 4)
        expected = "RELICLOST" if loss else "RELICOBTAINED"
        padded = cv.copyMakeBorder(
            255 - ink, 10, 10, 10, 10, cv.BORDER_CONSTANT, value=255
        )
        text = self.ocr.read(
            padded, mode=7, chars="ABCDEFGHIJKLMNOPQRSTUVWXYZ", scale=3
        )
        text = "".join(text.upper().split())
        controls = (
            "SELECT",
            "CHOOSE",
            "BUY",
            "CONFIRM",
            "PURCHASE",
            "DISCARD",
            "CANCEL",
        )
        if any(k in text for k in controls):
            self.details["relic_check"] = "controls"
            return False
        if text == expected:
            self.details["relic_method"] = "ocr"
            return True

        # The model can request a second OCR pass, never authorize a tap.
        def confirm_title():
            if hybrid_title(ink) != expected:
                return False
            retry = self.ocr.read(
                padded, mode=13, chars="ABCDEFGHIJKLMNOPQRSTUVWXYZ", scale=2
            )
            retry = "".join(retry.upper().split())
            if any(k in retry for k in controls):
                self.details["relic_check"] = "controls"
                return False
            if retry == expected:
                self.details["relic_method"] = "hybrid+ocr"
                return True

            return False

        if self._hybrid("title", confirm_title):
            return True
        if self.details.get("relic_check") == "controls":
            return False

        # No fuzzy matching arbitrary words. Check letter spacing and the
        # inactive layer underneath before accepting a noisy or novel heading.
        filled = np.count_nonzero(ink, axis=0) > 2
        blanks = np.flatnonzero(~filled)
        gaps = np.split(blanks, np.flatnonzero(np.diff(blanks) > 1) + 1)
        words = [gap for gap in gaps if len(gap) >= 0.023 * w]
        if not (
            0.73 < filled.mean() < 0.99
            and 0.18 < ink.mean() / 255 < 0.82
            and 1 <= len(words) <= 3
            and max(map(len, words)) < 0.11 * w
        ):
            return False
        split = float(max(words, key=len).mean()) / w
        gap_matches = 0.46 < split < 0.60 if loss else 0.33 < split < 0.41
        if light >= 0.16 and gap_matches and (not text or text.startswith("RELIC")):
            self.details["relic_method"] = "spacing"
            return True
        # For unfamiliar titles require an intact card and the dim Next
        # silhouette behind this read-only overlay. Never infer a purchase.
        if edges < 0.80:
            return False
        x, t, width, ht, ref = FEATURES["eventNext"]
        behind = self.gray[t : t + ht, x : x + width]
        small = cv.resize(behind, ref.shape[::-1], interpolation=cv.INTER_AREA)
        dim = float(cv.matchTemplate(small, ref, cv.TM_CCOEFF_NORMED)[0, 0])
        self.details.update(relic_method="backdrop", relic_backdrop=round(dim, 3))
        return dim > 0.78 and 0.20 < small.mean() / ref.mean() < 0.58

    def relic_popup(self):
        """Identify a result overlay independently of the incoming route."""
        corner = self.gray[18:68, 1212:1262]
        if cv.countNonZero(cv.inRange(corner, 205, 255)) < 175:
            return False
        y, x = np.indices((32, 32))
        cross = (np.abs(np.abs(x - 15.5) - np.abs(y - 15.5)) <= 4).astype(np.uint8)
        target = (corner > 205).astype(np.uint8)
        _, confidence, _, (left, top) = cv.minMaxLoc(
            cv.matchTemplate(target, cross, cv.TM_CCOEFF_NORMED)
        )
        if confidence < 0.72 or np.mean(corner < 100) < 0.60:
            return False
        # Block actions through partially recognized overlays.
        self.details.update(relic_check="backdrop", relic_cross=round(confidence, 3))
        self.close_point = (1228 + left, 34 + top)
        if (
            np.mean(self.gray[::4, ::4] < 110) < 0.75
            or np.mean(self.gray[500:705, 930:1250] > 150) > 0.025
        ):
            return False
        bands = self._result_bands()
        self.details["relic_check"] = "banner"
        if len(bands) == 2:
            if bands[0][2] or not bands[1][2] or bands[1][0] - bands[0][0] < 170:
                return False
            layout = "gain_loss"
        elif len(bands) == 1:
            y, height, loss = bands[0]
            if not 235 <= y <= 360:
                return False
            layout = "loss" if loss else ("compact" if height < 68 else "standard")
        else:
            return False
        # A wide control below the cards can indicate a choice or purchase.
        y, height, _ = bands[-1]
        below = self.im[y + (155 if height < 68 else 196) : 700, 260:1020]
        pink = cv.inRange(below, (74, 15, 195), (220, 150, 255))
        pale = cv.inRange(below, (170, 170, 170), (255, 255, 255))
        if np.count_nonzero(np.count_nonzero(pink | pale, axis=1) > 100) > 14:
            self.details["relic_check"] = "controls"
            return False
        if not all(self._result_row(*band) for band in bands):
            return False
        self.details.update(relic_layout=layout, relic_check="matched")
        return True

    def panel_sample(self, popup=False):
        # Small in-memory comparison only. Never written to diagnostics.
        crop = self.gray[135:575, 415:865] if popup else self.gray[90:634, 640:1210]
        return cv.resize(crop, (96, 80), interpolation=cv.INTER_AREA)

    def same_panel(self, sample, popup=False):
        if sample is None:
            return False
        match = cv.matchTemplate(self.panel_sample(popup), sample, cv.TM_CCOEFF_NORMED)
        return match[0, 0] > 0.985

    def _event_header(self):
        # Anchor the content to the actual cyan bar, including short results
        # with a lower header. A post-battle Next has no such panel.
        cyan = cv.inRange(self.im[80:400, 620:1230], (196, 105, 0), (255, 255, 91))
        rows = np.flatnonzero(
            cv.reduce(cyan, 1, cv.REDUCE_SUM, dtype=cv.CV_32S)[:, 0] > 460 * 255
        )
        for bar in np.split(rows, np.flatnonzero(np.diff(rows) > 1) + 1):
            if 22 <= len(bar) <= 60:
                end = 80 + int(bar[-1])
                dark = np.mean(self.gray[end + 8 : end + 128, 655:1200] < 60)
                if dark >= 0.48:
                    return end
        return None

    def _moved_next(self):
        # A shifted control needs a unique active silhouette, class match and
        # exact OCR within an already anchored Event panel.
        roi = self.im[425:717, 650:1279]
        mask = cv.inRange(roi, (74, 15, 195), (220, 150, 255))
        contours, _ = cv.findContours(mask, cv.RETR_EXTERNAL, cv.CHAIN_APPROX_SIMPLE)
        boxes = [cv.boundingRect(c) for c in contours if cv.contourArea(c) > 1800]
        if len(boxes) != 1:
            return None
        x, y, w, h = boxes[0]
        if not (
            175 <= w <= 240
            and 38 <= h <= 63
            and x >= 135
            and y > 0
            and x + w < mask.shape[1]
            and y + h < mask.shape[0]
        ):
            return None
        if np.mean(mask[y : y + h, x : x + w] > 0) < 0.60:
            return None
        # Reject screens with selectable wide rows above or beside the button.
        if (
            np.count_nonzero((self.gray[300:710, 660:1200] > 165).sum(axis=1) > 340)
            > 12
        ):
            return None
        cx, cy = 650 + x + w // 2, 425 + y + h // 2
        label = 255 - self.gray[cy - 17 : cy + 15, cx - 43 : cx + 48]
        if not self.hybrid_button(label, "next"):
            return None
        self.details.update(event_check="next", shifted=True)
        return cx, cy

    def _next_button(self):
        score = self.score("eventNext")
        dx, dy = self.offsets.get("eventNext", (0, 0))
        if score < 0.78:
            # Search a bounded region only on confirmed result panels.
            x, y, w, h, ref = FEATURES["eventNext"]
            region = self.gray[590:718, 970:1278]
            scaled = cv.resize(
                region,
                None,
                fx=ref.shape[1] / w,
                fy=ref.shape[0] / h,
                interpolation=cv.INTER_AREA,
            )
            _, peak, _, (i, j) = cv.minMaxLoc(
                cv.matchTemplate(scaled, ref, cv.TM_CCOEFF_NORMED)
            )
            if peak > score:
                dx = 970 + round(i * w / ref.shape[1]) - x
                dy = 590 + round(j * h / ref.shape[0]) - y
                score = peak
        self.details["event_next"] = round(score, 3)
        if score < 0.60:
            return self._moved_next()
        pink = cv.inRange(
            self.im[653 + dy : 682 + dy, 1060 + dx : 1240 + dx],
            (74, 15, 195),
            (220, 150, 255),
        )
        ratio = cv.countNonZero(pink) / pink.size
        self.details["event_pink"] = round(ratio, 3)
        if ratio <= 0.38:
            self.details["event_check"] = "dim"
            return None
        if score <= 0.78:
            label = 255 - self.gray[652 + dy : 684 + dy, 1106 + dx : 1197 + dx]
            if not self.hybrid_button(label, "next"):
                return None
        self.details["event_check"] = "next"
        return 1153 + dx, 667 + dy

    def event(self, *, next_only=False):
        if "relic_check" in self.details:
            return None
        end = self._event_header()
        if end is None:
            self.details.update(
                event_check="header", event_next=round(self.score("eventNext"), 3)
            )
            return None
        self.details.update(event_header=end, event_check="button")
        point = self._next_button()
        if point or next_only or self.details["event_check"] == "dim":
            return point
        # Keep the existing choice policy confined to the known option layout.
        if end > 266 or np.mean(self.gray[250:370, 655:1200] < 60) < 0.48:
            return None
        a = self.gray[280:648, 659:1190]
        bright = np.where((a > 135).sum(axis=1) > 427)[0]
        for group in np.split(bright, np.where(np.diff(bright) > 3)[0] + 1):
            if 26 <= len(group) <= 80:
                self.details["event_check"] = "option"
                return 910, int((group[0] + group[-1]) // 2 + 280)
        return None

    def run_result(self, banner):
        pair = self.run_progress()
        self.details["result_progress"] = pair or "OCR?"
        if pair:
            current, total = pair
            defeat = banner is not None and self.defeat_banner(banner)
            self.details["result_defeat"] = (
                defeat if banner is not None else "no banner"
            )
            if current == total and not defeat:
                return "clear"
            if current < total and defeat:
                return "defeat"
        return "unknown"

    def run_progress(self):
        # Confirmed Search Results only. Require both OCR segmentation modes.
        patch = 255 - self.gray[184:249, 630:784]
        labels = {self.ocr.read(patch, mode, "0123456789/").strip() for mode in (7, 13)}
        if "" in labels:
            # Retry only missing evidence, never override conflicting readings.
            alt = cv.threshold(patch, 0, 255, cv.THRESH_BINARY | cv.THRESH_OTSU)[1]
            retry = {
                self.ocr.read(alt, mode, "0123456789/", scale=2).strip()
                for mode in (7, 13)
            }
            if len(retry) != 1 or "" in retry or labels - {""} - retry:
                return None
            labels = retry
        if len(labels) == 1:
            match = re.fullmatch(r"(\d{1,3})/([1-9]\d{0,2})", labels.pop())
            if match:
                current, total = map(int, match.groups())
                if current <= total:
                    return current, total
        return None

    def defeat_banner(self, crop):
        for patch in (
            255 - crop,
            cv.threshold(crop, 150, 255, cv.THRESH_BINARY_INV)[1],
        ):
            text = self.ocr.read(patch, 7, "ABCDEFGHIJKLMNOPQRSTUVWXYZ", scale=1)
            if text.strip() != "DEFEAT":
                return False
        return True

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

    def daily_exhausted(self):
        # English Daily footer, normalized to 720p. Never infer from Stock or price.
        strip = self.gray[585:614, 173:411]
        if np.mean(strip < 170) < 0.5:
            return False
        previous = None
        for threshold in (175, 205):
            mask = cv.threshold(strip, threshold, 255, cv.THRESH_BINARY_INV)[1]
            # A vertical stroke at the left edge can precede Today's Limit.
            text = "".join(self.ocr.read(mask).lower().split())
            match = re.fullmatch(r"[|]?today['’]?slimit:(0/[1-9][0-9]*)", text)
            if not match:
                return False
            fraction = self.ocr.read(mask[:, 150:], chars="0123456789/")
            if fraction != match[1] or previous not in (None, fraction):
                return False
            previous = fraction
        return True

    def daily_locked(self, point):
        # Disabled tab is dark across its entire face, including both margins.
        x, y = point
        return np.mean(self.gray[y - 11 : y + 11, x - 58 : x + 58] < 125) > 0.90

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

    def recovery_prompt(self):
        """Only inspect a stalled, game-anchored screen. Do not log OCR text."""
        gray = self.gray
        if (
            np.mean(gray[::6, :250:6] < 120) < 0.85
            or np.mean(gray[::6, 1030::6] < 120) < 0.85
        ):
            return None
        # Reuse the game's full-screen result geometry. Require the cross,
        # inactive backdrop, a bright card and no choice controls.
        if "relic_check" in self.details:
            if (
                self.details["relic_check"] != "title"
                or self.details.get("relic_edges", 0) < 0.80
                or self.details.get("relic_cross", 0) < 0.8
            ):
                return None
            if np.max(gray[525:575, 275:325]) > 120:
                return None
            bands = self._result_bands()
            if len(bands) != 1:
                return None
            y, h, _ = bands[0]
            text = self.ocr.read(
                255 - gray[y - h // 2 : y + h // 2, 415:865], scale=2
            ).lower()
            if len(re.sub("[^a-z]", "", text)) < 4 or self._unsafe_prompt(text):
                return None
            if np.mean(gray[y + 60 : y + 140, 500:780] > 180) < 0.15:
                return None
            return "outside", (300, 550)

        # Look for a single centered, light information panel on a dim layer.
        contours, _ = cv.findContours(
            cv.inRange(gray, 175, 255), cv.RETR_EXTERNAL, cv.CHAIN_APPROX_SIMPLE
        )
        panels = [cv.boundingRect(c) for c in contours if cv.contourArea(c) > 90000]
        if len(panels) != 1:
            return None
        x, y, w, h = panels[0]
        if not (
            480 <= w <= 860
            and h >= 200
            and abs(x + w / 2 - 640) < 60
            and 30 < y
            and y + h < 714
        ):
            return None
        if np.mean(gray[y : y + h, x : x + w] > 170) < 0.72:
            return None
        region = self.im[max(0, y - 70) : y + h, x : x + w]
        text = " ".join(self.ocr.read(region, mode=6, scale=1).lower().split())
        if re.search(
            r"\b(sign in|log in|login required|verification code|verify your identity|password|captcha)\b",
            text,
        ):
            return "account", ()
        if self._unsafe_prompt(text) or not re.search(
            r"\b(obtained|received|unlocked|rewards?|completed)\b", text
        ):
            return None
        # A transaction can also have OK. Reject colored actions and require
        # one neutral label, no adjacent labels and no text below it.
        if np.count_nonzero(cv.inRange(region, (55, 0, 190), (220, 155, 255))) > 800:
            return None
        # Taller footers sometimes place the only caption above the usual row.
        # Require two independent Close reads and a blank strip below it.
        row = gray[y + h - 84 : y + h - 6, x + 12 : x + w - 12]
        if text.endswith(" close") and np.min(row) > 160 and h >= 300:
            upper = gray[y + h - 150 : y + h - 84, x + 12 : x + w - 12]
            if np.mean(upper > 170) < 0.9:
                return None
            left, top, width, height = cv.boundingRect(cv.inRange(upper, 0, 110))
            if not (
                35 <= width <= 150
                and 15 <= height <= 38
                and abs(left + width / 2 - upper.shape[1] / 2) < 18
            ):
                return None
            if self.ocr.read(upper, scale=2).lower().strip() == "close":
                return "close", (
                    x + 12 + left + width // 2,
                    y + h - 150 + top + height // 2,
                )
            return None
        if np.mean(row > 170) < 0.86:
            return None
        ink = cv.inRange(row, 0, 110)
        l, t, bw, bh = cv.boundingRect(ink)
        if not (
            25 <= bw <= 180
            and 15 <= bh <= 38
            and abs(l + bw / 2 - row.shape[1] / 2) < 15
        ):
            return None
        caption = self.ocr.read(row, scale=2).lower().strip()
        if not caption:
            crop = row[max(0, t - 5) : t + bh + 5, max(0, l - 8) : l + bw + 8]
            caption = self.ocr.read(crop, mode=7, scale=3).lower().strip()
        if caption not in ("close", "ok", "continue", "next") or not text.endswith(
            " " + caption
        ):
            return None
        return caption, (x + 12 + l + bw // 2, y + h - 84 + t + bh // 2)

    @staticmethod
    def _unsafe_prompt(text):
        return bool(
            re.search(
                "select|choose|confirm|buy|pay|exchange|sell|spend|purchase|cost|diamond|gem|discard|cancel|retire|give up|abandon|quit|leave|reset|trade|login|sign in|password|verify|delete|consume|use ore|[?]",
                text.lower(),
            )
        )

    def retry_network(self):
        # Only a single unambiguous Retry button on a connection error.
        box = self.gray[230:470, 360:920]
        if cv.mean(box)[0] < 165 or np.count_nonzero(box < 120) < 100:
            return None
        body = self.ocr.read(self.im[232:460, 342:938], 6, scale=1).lower()
        body = " ".join(body.split())
        if re.search(
            r"\b(password|captcha|purchase|payment|spend|delete|verify)\b", body
        ):
            return None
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
