"""Decision layer. Only committed actions can change the session."""

import random
import re
import time
from dataclasses import dataclass

GROUPS = ["Daily", "Type Gear", "Mining", "Artifacts"]
TABS = ["Physical", "EN", "Agile"]
SIDE = [(80, y) for y in (230, 317, 402, 488)]
TOP = [(x, 124) for x in (243, 398, 552)]
ITEMS = {}


def add(section, tab, title, names):
    for i, label in enumerate(names):
        ITEMS[f"{section}{tab}{i}"] = f"{title} · {label}"


for i, name in enumerate(TABS):
    add(1, i, "Type Gear / " + name, ["Sensor", "Actuator", "Battery", "Jet Engine"])
    add(3, i, "Artifacts / " + name, ["HP", "ATK", "DEF", "AS", "CRT"])
add(2, 0, "Mining", ["Funds", "Training Report", "Technical Report"])
for i in range(2):
    add(
        0,
        i,
        "Daily / Skill Report " + ("I", "II")[i],
        ["Aggressive", "Smart", "Shy", "Cute", "Comical", "Clever"],
    )

# Minimum capture intervals in seconds for active, waiting and battle screens.
INTERVALS = {
    "eco": (0.85, 1.50, 2.20),
    "balanced": (0.30, 0.65, 1.25),
    "performance": (0.10, 0.36, 0.75),
}
# Only category preferences are portable. Enabling capture requires fresh
# consent in the GUI, even if a downloaded config contains an enable flag.
DEFAULT = {
    "sample_unknown": True,
    "sample_failed": True,
    "sample_boss": True,
    "sample_all": False,
    "dedup": True,
    "limit_mb": 500,
    "performance": "balanced",
    "skip": True,
    "area": 50,
    "runs": 1,
    "routes": ["unknown", "event", "risky", "battle", "shop"],
    "buffs": ["ore", "speed", "atk"],
    "items": ["202", "100"],
    "extra": False,
    "spend": True,
    "dry": True,
    "recover": True,
    "serial": "",
    "adb": "",
}
LABEL = {
    "unknown": "Unknown",
    "event": "Event",
    "risky": "Risky Battle",
    "battle": "Battle",
    "shop": "Shop",
    "boss": "Boss Battle",
    "rest": "Rest",
    "help": "Help",
    "ore": "Tatsumiya Ore",
    "speed": "Speed",
    "atk": "ATK",
}


def validate(raw):
    out = {k: raw.get(k, v) for k, v in DEFAULT.items()}
    for k, value in DEFAULT.items():
        if type(out[k]) is not type(value):
            raise ValueError("Sai định dạng " + k)
    if not 1 <= out["limit_mb"] <= 5000:
        raise ValueError("Giới hạn ảnh từ 1 đến 5000 MiB.")
    if out["performance"] not in INTERVALS:
        raise ValueError("Chế độ hiệu năng không hợp lệ.")
    if out["area"] < 1 or not 0 <= out["runs"] <= 9999:
        raise ValueError("Area phải là số nguyên dương, số lượt từ 0 đến 9999.")
    for k in ("routes", "buffs"):
        if sorted(out[k]) != sorted(DEFAULT[k]):
            raise ValueError("Danh sách ưu tiên không hợp lệ.")
    if any(i not in ITEMS for i in out["items"]) or len(set(out["items"])) != len(
        out["items"]
    ):
        raise ValueError("Kiểm tra danh sách Tune-up.")
    if out["spend"] and not out["items"] and not out["extra"]:
        raise ValueError("Chọn vật phẩm hoặc tắt tự mua.")
    return out


def classify(title, desc):
    name = re.sub("[^a-z]", "", title.lower())
    text = re.sub(r"\s+", " ", desc.lower())
    if "tatsumiya" in name or re.search(r"tatsumiya|more\s*ore|\bore\b", text):
        return "ore"
    if re.search(r"enem|foe", text) and not re.search("allies|ally", text):
        return None
    # Override scales its damage with ally ATK without granting an ATK buff.
    # The description is a second cue when OCR misses the card name.
    if name == "override" or re.search(
        r"\b(?:dmg|damage)\b.*\bbased on\b.{0,45}\batk\b", text
    ):
        return None
    if "boostgear" in name or re.search(r"\b(spd|speed|attack speed)\b", text):
        return "speed"
    if name in ("powerforce", "resonance") or re.search(r"\batk\b(?! skill)", text):
        return "atk"
    return None


@dataclass(frozen=True)
class Action:
    code: str
    title: str
    point: tuple = ()
    value: object = None
    delay: float = 1.1


def next_delay(mode, action):
    """Check the next state earlier. Keep the scroll, network and login waits."""
    active = INTERVALS[mode][0]
    if mode == "eco" or action.code in ("scroll", "retry", "login"):
        return max(active, action.delay)
    quick = {
        "start": 0.35,
        "skip": 0.30,
        "route": 0.30,
        "battle_end": 0.30,
        "buy": 0.50,
        "max": 0.35,
        "done": 0.50,
        "discard": 0.50,
        "results": 0.45,
        "complete": 0.10,
        "skip_item": 0.10,
    }
    return max(
        active, quick.get(action.code, 0.25) * (1.6 if mode == "balanced" else 1)
    )


WAIT = Action("wait", "Chờ nhận diện")


class Pilot:
    def __init__(self, cfg):
        self.cfg = validate(cfg)
        self.runs = self.earned = self.purchases = 0
        self.verified = self.finishing = self.pending_quit = False
        self.reward = self.last_purchase = None
        self.skipped = set()
        self.skip_count = 0
        self.last_skip = 0.0
        self.boss = False
        self.queue = list(self.cfg["items"])
        if self.cfg["extra"]:
            self.queue += [k for k in ITEMS if k not in self.queue]
        self.choice = None
        self.reset_area_search()

    def reset_area_search(self):
        self.area_opens = self.area_verifies = self.area_backs = 0
        self.area_best = None
        self.area_stalls = 0

    def area_exhausted(self, action):
        # Count committed gestures, not frames. A changing list can still
        # oscillate without getting closer to the requested Area.
        if action.code == "scroll":
            return (
                self.area_stalls >= 3
                and abs(action.value - self.cfg["area"]) >= self.area_best
            )
        return (
            (action.code == "open" and self.area_opens >= 2)
            or (action.code == "verify" and self.area_verifies >= 2)
            or (action.code == "back" and self.area_backs >= 2)
        )

    def decide(self, s):
        area = self.cfg["area"]
        if s.has("skip", threshold=0.72):
            ready = self.skip_count == 0 or time.monotonic() - self.last_skip >= 1.5
            if self.cfg["skip"] and ready and self.skip_count < 3 and s.can_skip():
                attempt = self.skip_count + 1
                return Action("skip", f"SKIP · {attempt}/3", (1201, 66), attempt, 1.35)
            return Action("battle", "Đang chiến đấu")
        if s.relic_popup():
            return Action("relic_obtained", "Đóng RELIC OBTAINED", (1237, 43))
        if s.achievements_unlocked():
            return Action("achievement", "Đóng Achievements Unlocked", (640, 649))
        if self.pending_quit and s.discard_warning():
            return Action("discard", "Xác nhận bỏ Ore dư", (752, 546), delay=2)
        if s.tune_up():
            return self.tune(s)
        if s.has("results", "oreLabel", "resultsNext"):
            return Action(
                "results", "Đọc kết quả và tiếp tục", (1147, 675), s.total(), 1.7
            )
        if s.has("report", "next", threshold=0.73):
            return Action("battle_end", "Kết thúc trận", (1150, 673), delay=1.6)
        if s.has("route", "routeBtn"):
            options, selected = s.route()
            if not options:
                return WAIT
            order = ["boss"] + self.cfg["routes"] + ["rest", "help"]
            kind, x, y = min(
                options, key=lambda v: (order.index(v[0]), abs(v[2] - selected))
            )
            if abs(y - selected) > 36:
                return Action("pick", "Chọn " + LABEL[kind], (x, y), kind)
            return Action("route", "Vào " + LABEL[kind], (1160, 655), kind, 1.8)
        if s.has("relic"):
            if not all(
                s.gray[389:507, x : x + 225].mean() < 110 for x in (145, 505, 865)
            ):
                return WAIT
            if self.choice is None:
                cards = s.relics()
                tags = [classify(*c) for c in cards]
                i = next((tags.index(k) for k in self.cfg["buffs"] if k in tags), None)
                if i is None:
                    i = random.randrange(3)
                self.choice = Action(
                    "buff",
                    f"Relic {i + 1} · " + LABEL.get(tags[i], "Ngẫu nhiên"),
                    (280 + 360 * i, 405),
                )
            return self.choice
        if s.has("choose", "confirm"):
            rows = s.area_rows()
            s.details.update(
                area_screen="list",
                area_read=rows[0][0] if rows else None,
                area_target=area,
            )
            if not rows:
                return WAIT
            for num, y in rows:
                if num == area:
                    if s.selected_area(y):
                        return Action(
                            "verify", "Xác nhận Area " + str(area), (757, 650), y
                        )
                    return Action("select", "Chọn Area " + str(area), (514, y))
            if rows[-1][0] < area < rows[0][0]:
                # Missing row during a scroll transition. Read the next frame.
                return WAIT
            distance = rows[-1][0] - area if area < rows[-1][0] else rows[0][0] - area
            # Close to the target, scroll just far enough to bring it
            # comfortably into view. Avoid jumping past it repeatedly.
            span = min(342, 75 * (abs(distance) + 1))
            y1, y2 = (552, 552 - span) if distance > 0 else (210, 210 + span)
            return Action(
                "scroll",
                f"Tìm Area {area} · đang ở {rows[0][0]}",
                (552, y1, 552, y2, 180 if abs(distance) > 17 else 560),
                rows[0][0],
                1.35,
            )
        if s.has("dive", "selectArea", "prepare"):
            if self.finishing:
                return Action("complete", "Đã trở về Maze Dive")
            current = s.lobby_area()
            s.details.update(area_screen="lobby", area_read=current, area_target=area)
            if current != area and (current is not None or not self.verified):
                return Action("open", "Mở danh sách Area", (1118, 167), current)
            return Action("prepare", "Dùng đội hình hiện tại", (1139, 593), current)
        if s.has("prep", "explore"):
            actual = s.prepared_area()
            s.details.update(area_screen="prep", area_read=actual, area_target=area)
            if actual is None:
                return WAIT
            if actual != area:
                return Action("back", f"Area {actual} chưa đúng, chọn lại", (49, 30))
            return Action("start", f"Bắt đầu Area {area}", (1164, 681), delay=3)
        if s.has("leave") and s.score("status") > 0.42:
            return Action("leave", "Bỏ qua hỗ trợ / Shop trong Maze", (1150, 670))
        if s.has("helper", "ok"):
            return Action("helper", "Giữ đội hình đang hiển thị", (1165, 676))
        if s.has("quest", "maze"):
            return Action("maze", "Vào Maze Dive", (1118, 249), delay=2)
        if s.has("home", "gifts"):
            return Action("quest", "Mở Quest", (771, 668), delay=2)
        if s.has("title", "world", threshold=0.74):
            return Action(
                "login", "Vào game bằng phiên đã đăng nhập", (636, 626), delay=5
            )
        event = s.event()
        if event:
            return Action("event", "Event · lựa chọn đầu / tiếp tục", event)
        if self.cfg["recover"]:
            retry = s.retry_network()
            if retry:
                return Action("retry", "Thử kết nối lại", retry, delay=4)
        return WAIT

    def tune(self, s):
        ore = s.ore()
        if ore is None:
            return Action("wait", "Tune-up · chưa đọc được Ore")
        if self.last_purchase is not None and ore >= self.last_purchase:
            return Action("blocked", "Chưa xác nhận được Ore đã giảm sau khi mua")
        if ore == 0 or not self.cfg["spend"]:
            return Action(
                "done", f"Hoàn tất Tune-up · còn {ore} Ore", (1164, 664), ore, 2
            )
        if not s.multiplier_ready():
            return Action("max", "Đổi hệ số mua sang MAX", (1242, 124))
        group = s.tab(SIDE)
        if group is None:
            return Action("wait", "Tune-up · chưa rõ nhóm vật phẩm")
        tab = 0 if group == 2 else s.tab(TOP)
        if tab is None:
            return Action("wait", "Tune-up · chưa rõ tab")
        s.details.update(group=GROUPS[group], tab=tab)
        for key in self.queue:
            if key in self.skipped:
                continue
            section, sub, slot = map(int, key)
            if group != section:
                return Action("section", "Mở " + GROUPS[section], SIDE[section])
            if tab != sub:
                return Action("tab", "Chọn " + ITEMS[key].split(" · ")[0], TOP[sub])
            state, button = s.item_state(slot)
            s.details.update(item=key, item_state=state)
            if state == "unknown":
                return Action("wait", "Chưa xác nhận được nút mua · " + ITEMS[key])
            if state == "active" and button:
                return Action(
                    "buy", f"{ITEMS[key]} · có {ore} Ore", button, (key, ore), 2.2
                )
            return Action(
                "skip_item",
                ("LvMAX · " if state == "LvMAX" else "Không mua được · ") + ITEMS[key],
                value=key,
                delay=0.05,
            )
        return Action("done", f"Hết lựa chọn · còn {ore} Ore", (1164, 664), ore, 2)

    def commit(self, a):
        if a.code in ("route", "battle_end", "start", "complete", "results"):
            self.skip_count = 0
            self.last_skip = 0.0
            self.boss = a.code == "route" and a.value == "boss"
        if a.code == "skip":
            self.skip_count += 1
            self.last_skip = time.monotonic()
        if a.code in ("start", "complete"):
            self.reset_area_search()
        if a.code == "open":
            self.area_opens += 1
            self.verified = False
            self.area_best = None
            self.area_stalls = 0
        if a.code == "scroll":
            gap = abs(a.value - self.cfg["area"])
            if self.area_best is None or gap < self.area_best:
                self.area_best, self.area_stalls = gap, 0
            else:
                self.area_stalls += 1
        if a.code == "back":
            self.area_backs += 1
        if a.code == "verify":
            self.area_verifies += 1
            self.verified = True
        if a.code in ("back", "start", "login"):
            self.verified = False
        if a.code == "buff":
            self.choice = None
        if a.code == "results":
            self.reward = a.value
            self.finishing = True
        if self.last_purchase is not None and a.code in (
            "max",
            "section",
            "tab",
            "buy",
            "skip_item",
            "done",
        ):
            # Only a new Tune-up decision confirms the previous debit.
            self.purchases += 1
            self.last_purchase = None
        if a.code == "buy":
            self.last_purchase = a.value[1]
        if a.code == "skip_item":
            self.skipped.add(a.value)
        if a.code in ("complete", "discard", "start"):
            self.pending_quit = False
        if a.code == "done":
            self.pending_quit = True
            self.finishing = True
        if a.code == "complete":
            self.runs += 1
            self.earned += self.reward or 0
            self.reward = self.last_purchase = self.choice = None
            self.verified = True
            self.finishing = False
            self.skipped.clear()
