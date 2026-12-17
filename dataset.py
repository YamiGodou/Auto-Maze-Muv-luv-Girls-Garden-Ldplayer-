"""Local, opt-in PNG samples. No transport, background uploader or account data."""

import hashlib
import re
from pathlib import Path
from zipfile import ZIP_STORED, ZipFile, ZipInfo

import cv2 as cv
import numpy as np

CATEGORIES = frozenset(
    (
        "battle",
        "boss",
        "skip_success",
        "skip_failed",
        "routes",
        "relics",
        "events",
        "tune_up",
        "results",
        "unknown",
    )
)
TUNE = {"max", "tab", "section", "buy", "skip_item", "done", "blocked", "discard"}
MiB = 1024 * 1024


def category(action, boss, settings, *, outcome=None, stuck=False):
    """Candidate labels only. Never sample login, launcher or generic menus."""
    code = action.code
    if outcome == "unconfirmed":
        return "skip_failed" if settings["sample_failed"] else None
    if stuck and settings["sample_unknown"]:
        return "unknown"
    if boss and code in ("battle", "skip", "route", "pick"):
        return "boss" if settings["sample_boss"] else None
    if not settings["sample_all"]:
        return None
    if outcome == "quick":
        return "skip_success"
    if code in TUNE:
        return "tune_up"
    return {
        "route": "routes",
        "pick": "routes",
        "buff": "relics",
        "event": "events",
        "relic_obtained": "events",
        "close_result": "events",
        "battle": "battle",
        "skip": "battle",
        "battle_end": "results",
        "results": "results",
    }.get(code)


def linked(path):
    return path.is_symlink() or (hasattr(path, "is_junction") and path.is_junction())


class Dataset:
    """Only the application-created images for a single profile, with a hard cap."""

    def __init__(self, root, key):
        if not re.fullmatch(r"settings|player-[0-9a-f]{8}", key):
            raise ValueError("Invalid profile")
        self.path = Path(root) / "dataset" / key
        self.next_sample = {}
        self.previous = {}
        self.full = False
        self.used = None

    def check_path(self):
        if linked(self.path.parent) or linked(self.path):
            raise OSError("Dataset folder must be a local directory.")

    def files(self):
        self.check_path()
        for name in sorted(CATEGORIES):
            folder = self.path / name
            if linked(folder) or not folder.is_dir():
                continue
            for path in folder.iterdir():
                if (
                    re.fullmatch(r"[0-9a-f]{64}\.png", path.name)
                    and not linked(path)
                    and path.is_file()
                ):
                    yield path

    def usage(self):
        sizes = [p.stat().st_size for p in self.files()]
        return len(sizes), sum(sizes)

    def due(self, kind, now):
        return bool(kind and not self.full and now >= self.next_sample.get(kind, 0))

    def save(self, kind, image, now, settings, consent):
        if not consent.is_set() or kind not in CATEGORIES or not self.due(kind, now):
            return None
        self.next_sample[kind] = now + (15 if kind == "unknown" else 2)
        self.check_path()
        if self.used is None:
            self.used = self.usage()[1]
        if settings["dedup"]:
            small = cv.resize(image, (80, 45), interpolation=cv.INTER_AREA)
            if (
                kind in self.previous
                and np.mean(cv.absdiff(small, self.previous[kind])) < 3
            ):
                return None
            self.previous[kind] = small
        ok, packed = cv.imencode(".png", image, [cv.IMWRITE_PNG_COMPRESSION, 1])
        if not ok:
            raise OSError("PNG encoding failed")
        folder = self.path / kind
        if linked(folder):
            raise OSError("Invalid sample folder")
        target = folder / (hashlib.sha256(packed).hexdigest() + ".png")
        if target.exists():
            return None
        if self.used + packed.nbytes > settings["limit_mb"] * MiB:
            self.full = True
            return "full"
        if not consent.is_set():
            return None
        folder.mkdir(parents=True, exist_ok=True)
        with target.open("xb") as out:
            out.write(packed)
        self.used += packed.nbytes
        return "saved"

    def export(self, destination):
        """Build a new local ZIP, excluding renamed, modified and unrelated files."""
        dest = Path(destination)
        if dest.suffix.lower() != ".zip" or str(dest).startswith(("//", "\\\\")):
            raise ValueError("Choose a new local ZIP file.")
        files = list(self.files())
        if not files:
            raise ValueError("Chưa có ảnh mẫu để xuất.")
        count = 0
        with dest.open("xb") as output:
            try:
                with ZipFile(output, "w", compression=ZIP_STORED) as archive:
                    for p in files:
                        if linked(p) or linked(p.parent) or p.stat().st_size > 10 * MiB:
                            continue
                        data = p.read_bytes()
                        if (
                            not data.startswith(b"\x89PNG\r\n\x1a\n")
                            or hashlib.sha256(data).hexdigest() != p.stem
                        ):
                            continue
                        count += 1
                        # No original names, absolute paths, file dates or device IDs.
                        archive.writestr(
                            ZipInfo(f"{p.parent.name}/{count:05d}.png"), data
                        )
                    if not count:
                        raise ValueError("Chưa có ảnh mẫu để xuất.")
            except Exception:
                output.close()
                dest.unlink(missing_ok=True)
                raise
        return count
