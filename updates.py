"""Read-only GitHub release checks. No credentials, local paths or game data."""

import json
import re
import time
from urllib.request import Request, build_opener, HTTPRedirectHandler

VERSION = "0.10.1"
REPO = "YamiGodou/Auto-Maze-Muv-luv-Girls-Garden-Ldplayer-"
API = f"https://api.github.com/repos/{REPO}/releases/latest"
BASE = f"https://github.com/{REPO}/releases/tag/"


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def version(tag):
    if not isinstance(tag, str) or not re.fullmatch(
        r"v[0-9]{1,5}\.[0-9]{1,5}(?:\.[0-9]{1,5})?", tag
    ):
        raise ValueError("Invalid release")
    parts = tag[1:].split(".")
    return tuple(map(int, parts + ["0"] * (3 - len(parts))))


def release(data):
    if (
        not isinstance(data, dict)
        or data.get("draft") is not False
        or data.get("prerelease") is not False
    ):
        raise ValueError("Not a stable release")
    tag = data.get("tag_name")
    if version(tag) <= version("v" + VERSION):
        return None
    return tag, str(data.get("body") or "")[:16000]


def fetch():
    req = Request(
        API,
        headers={"User-Agent": "MazePilot", "Accept": "application/vnd.github+json"},
    )
    with build_opener(NoRedirect()).open(req, timeout=6) as r:
        raw = r.read(262145)
        if len(raw) > 262144:
            raise ValueError("Oversized release")
        return release(json.loads(raw))


def due(state):
    last = state.get("checked")
    return type(last) not in (float, int) or not 0 <= time.time() - last < 86400


def notes(body, vi):
    sections = re.split(r"(?m)^### (?:English|Tiếng Việt)\s*$", body)
    return (sections[2 if vi else 1] if len(sections) == 3 else body).strip()[:3500]
