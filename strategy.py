"""Decision layer. Only committed actions can change the session."""

import random
import re
import time
from dataclasses import dataclass

from smart import WEIGHTS, SmartPolicy, State

GROUPS = ["Daily", "Type Gear", "Mining", "Artifacts"]
TABS = ["Physical", "EN", "Agile"]
SIDE = [(80, y) for y in (230, 317, 402, 488)]
TOP = [(x, 124) for x in (243, 398, 552, 706)]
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

add(0, 2, "Daily / Disk", ["Update Disc"])
add(0, 3, "Daily / Unit", ["Update Unit"])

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
    "smart": False,
    "smart_overnight": False,
    "smart_fallback": False,
    "smart_mode": "balanced",
    "smart_hp": 30,
    "smart_ore": 3000,
    "routes": ["unknown", "event", "risky", "battle", "shop"],
    "buffs": ["ore", "speed", "atk"],
    "items": ["202", "100"],
    "extra": False,
    "spend": True,
    "dry": False,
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
    if (
        out["smart_mode"] not in WEIGHTS
        or not 1 <= out["smart_hp"] <= 100
        or not 1 <= out["smart_ore"] <= 999999
    ):
        raise ValueError("Thiết lập chiến thuật thông minh không hợp lệ.")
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
    daily_batch: tuple = ()
    exhausted_tab: str = ""


def next_delay(mode, action, capture_s=0):
    """Check the next state earlier. Keep the scroll, network and login waits."""
    active = INTERVALS[mode][0]
    if mode == "eco" or action.code in ("scroll", "retry", "login"):
        return max(active, action.delay)
    # Account for capture time only on navigation, never shorten input guards.
    if (
        action.code in ("route", "battle_end", "results", "tab", "section", "pick")
        and capture_s > 0
    ):
        base = next_delay(mode, action)
        return max(active, base - min(base * 0.25, capture_s / 2))
    quick = {
        "start": 0.35,
        "skip": 0.30,
        "route": 0.22,
        "battle_end": 0.22,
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
CLOSE_AUTO = Action("close_auto", "Phục hồi 1/1 · đóng bảng Auto", (290, 658))


class Pilot:
    def __init__(self, cfg):
        self.cfg = validate(cfg)
        self.smart = SmartPolicy(self.cfg) if self.cfg["smart"] else None
        self.runs = self.earned = self.purchases = 0
        self.verified = self.finishing = self.pending_quit = False
        self.reward = self.last_purchase = None
        self.maxed = {}
        self.daily_empty = set()
        self.started_here = False
        self.resumed = 0
        self.skipped = set()
        self.skip_count = 0
        self.last_skip = 0.0
        self.boss = False
        self.queue = list(self.cfg["items"])
        if self.cfg["extra"]:
            self.queue += [k for k in ITEMS if k not in self.queue]
        self.choice = None
        self.entry = None
        self.exploring = False
        self.team = self.visible_team = None
        self.home_used = self.auto_used = self.reward_closed = False
        self.dismissed_panel = self.next_panel = None
        self.next_point = None
        self.next_retried = False
        self.close_retried = False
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

    def preparation(self, s):
        area = self.cfg["area"]
        actual = s.prepared_area()
        s.details.update(area_screen="prep", area_read=actual, area_target=area)
        if actual is None:
            return WAIT
        if actual != area:
            return Action("back", f"Area {actual} chưa đúng, chọn lại", (49, 30))
        if (self.home_used or self.auto_used) and any(
            not s.team_matches(ref)
            for ref in (self.team, self.visible_team)
            if ref is not None
        ):
            return Action(
                "wait",
                "Đội hình hoặc Memory khác sau phục hồi. Kiểm tra trước khi tiếp tục.",
            )
        return Action("start", f"Bắt đầu Area {area}", (1164, 681), delay=3)

    def entry_action(self, s, elapsed):
        # Only a fresh pair of frames of the expected destination can advance.
        # The Home detour is allowed once, before Explore, never mid-run.
        s.details.update(
            entry=self.entry, home_used=self.home_used, auto_used=self.auto_used
        )
        if self.entry == "home":
            if s.has("home", "gifts"):
                return Action("quest", "Mở Quest", (771, 668), delay=2)
            return WAIT
        if self.entry == "quest":
            if s.has("quest", "maze"):
                return Action("maze", "Vào Maze Dive", (1118, 249), delay=2)
            return WAIT
        lobby = s.has("dive", "selectArea", "prepare")
        if self.entry == "lobby":
            if lobby and s.game_home_visible():
                return Action("returned", "Đã về Maze Dive · kiểm tra lại Area")
            return WAIT
        prep = s.has("prep", "explore")
        if prep:
            action = self.preparation(s)
            if action != WAIT:
                return action
        if (
            not prep
            and not lobby
            and self.cfg["recover"]
            and not self.auto_used
            and s.auto_dialog()
        ):
            return CLOSE_AUTO
        if (
            elapsed >= 15
            and self.cfg["recover"]
            and not self.home_used
            and (lobby or prep)
            and s.game_home_visible()
        ):
            return Action(
                "recover_home", "Phục hồi 1/1 · về Home trong game", (1089, 35)
            )
        return Action("wait", "Đã khóa Prepare · chờ Quest Preparation")

    def decide(self, s, elapsed=0):
        area = self.cfg["area"]
        if self.entry:
            return self.entry_action(s, elapsed)
        # Read overlays even when the previous route is unknown or the
        # session starts mid-result. A partial match blocks underlying actions.
        overlay = s.relic_popup()
        if self.reward_closed:
            if (
                overlay
                and self.cfg["recover"]
                and not self.close_retried
                and elapsed >= 3
                and s.same_panel(self.dismissed_panel, popup=True)
            ):
                return Action(
                    "close_result",
                    "Phục hồi 1/1 · đóng bằng ×",
                    s.close_point,
                    s.details["relic_layout"],
                )
            if not overlay and "relic_check" not in s.details:
                point = s.event(next_only=True)
                if point:
                    return Action("event", "Đã đóng Relic · Next", point, "next")
                if s.has("route", "routeBtn"):
                    return self.route_action(s, elapsed)
                if self.smart and self.cfg["recover"] and elapsed >= 5:
                    # Some transitions bypass Next. Only resume on a complete
                    # known result screen, never on a lone button underneath.
                    if s.has("results", "oreLabel", "resultsNext"):
                        return Action(
                            "results",
                            "Đọc kết quả và tiếp tục",
                            (1147, 675),
                            s.total(),
                            1.7,
                        )
                    if s.has("report", "next", threshold=0.73):
                        return Action(
                            "battle_end", "Kết thúc trận", (1150, 673), delay=1.6
                        )
            return Action("wait", "Đang chờ Next hoặc bản đồ sau thông báo")
        if overlay:
            layout = s.details["relic_layout"]
            title = (
                "Đóng thông báo kết quả"
                if s.details.get("relic_method") == "backdrop"
                else {
                    "loss": "Đóng RELIC LOST",
                    "gain_loss": "Đóng RELIC OBTAINED / RELIC LOST",
                }.get(layout, "Đóng RELIC OBTAINED")
            )
            return Action("relic_obtained", title, (300, 550), layout)
        if "relic_check" in s.details:
            return WAIT
        if s.has("skip", threshold=0.72):
            ready = self.skip_count == 0 or time.monotonic() - self.last_skip >= 1.5
            if self.cfg["skip"] and ready and self.skip_count < 3 and s.can_skip():
                attempt = self.skip_count + 1
                return Action("skip", f"SKIP · {attempt}/3", (1201, 66), attempt, 1.35)
            return Action("battle", "Đang chiến đấu")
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
            return self.route_action(s, elapsed)
        if s.has("relic"):
            if not all(
                s.gray[389:507, x : x + 225].mean() < 110 for x in (145, 505, 865)
            ):
                return WAIT
            if self.smart:
                cards = s.relics(retry_blank=True)
                partial = any(not t.strip() and not d.strip() for t, d in cards)
                if len(cards) != 3 or (
                    partial and (elapsed < 3 or not self.cfg["recover"])
                ):
                    return Action("wait", "Chờ đọc đủ ba thẻ Relic")
                chosen = self.smart.relic(cards, [classify(*c) for c in cards])
                if chosen is None:
                    return Action("wait", "Relic có rủi ro · đang kiểm tra lại")
                i, tag = chosen
                title = LABEL.get(tag, "?")
                if partial:
                    title += " · OCR?"
                return Action(
                    "buff",
                    f"Smart · Relic {i + 1} · {title}",
                    (280 + 360 * i, 405),
                    tag or "unknown",
                )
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
                    tags[i] or "unknown",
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
            if self.exploring:
                return WAIT
            current = s.lobby_area()
            s.details.update(area_screen="lobby", area_read=current, area_target=area)
            if current != area and (current is not None or not self.verified):
                return Action("open", "Mở danh sách Area", (1118, 167), current)
            return Action("prepare", "Dùng đội hình hiện tại", (1139, 593), current)
        if s.has("prep", "explore"):
            return WAIT if self.exploring else self.preparation(s)
        if self.smart:
            exit_info = s.maze_exit()
            if not exit_info and self.cfg["recover"] and elapsed >= 5:
                exit_info = s.maze_exit(rescue=True)
            if exit_info:
                panel, point = exit_info
                title = {
                    "shop": "Leave · rời Shop",
                    "support": "Leave · bỏ qua chọn hỗ trợ",
                    "support_list": "Leave · rời danh sách hỗ trợ",
                }[panel]
                return Action("leave", title, point, panel)
        elif s.has("leave") and s.score("status") > 0.42:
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
        if (
            self.cfg["recover"]
            and not self.exploring
            and not self.auto_used
            and s.auto_dialog() is True
        ):
            return CLOSE_AUTO
        event = s.event()
        if self.smart and not event and s.details.get("event_check") == "button":
            return self.smart_event(s, elapsed)
        if (
            not self.smart
            and not event
            and elapsed >= 5
            and self.cfg["recover"]
            and s.details.get("event_check") == "button"
        ):
            _, rows = s.event_options(rescue=True)
            if rows:
                return Action(
                    "event",
                    "Event · Classic · OCR 2",
                    min(rows.values(), key=lambda point: point[1]),
                    "option",
                )
        if event:
            if s.details.get("event_check") == "next":
                if s.same_panel(self.next_panel):
                    if (
                        self.smart
                        and self.cfg["recover"]
                        and elapsed >= 15
                        and not self.next_retried
                        and event == self.next_point
                        and s.details.get("event_pink", 0) > 0.55
                        and s.details.get("event_next", 0) >= 0.85
                    ):
                        return Action("event", "Smart · Next 1/1", event, "next")
                    s.details["event_check"] = "unchanged"
                    return Action("wait", "Đã bấm Next · chờ chuyển màn")
                return Action("event", "Event · Next", event, "next")
            if self.smart:
                return self.smart_event(s, elapsed)
            return Action("event", "Event · lựa chọn đầu", event, "option")
        if self.cfg["recover"]:
            retry = s.retry_network()
            if retry:
                return Action("retry", "Thử kết nối lại", retry, delay=4)
        return WAIT

    def smart_event(self, s, elapsed=0):
        if self.smart.option_sent:
            return Action("wait", "Đã chọn Event · chờ kết quả")
        name, buttons = s.event_options()
        # Compare both frames in memory, without copying OCR text to diagnostics.
        s.smart_event_key = (name, tuple(sorted(buttons.items())))
        caption, reason = self.smart.event_choice(
            name, buttons, s.details["event_check"] == "option"
        )
        if (
            caption is None
            and elapsed >= 5
            and (
                not buttons
                or not re.search("[a-z]{2}", min(buttons, key=lambda k: buttons[k][1]))
                or s.details["event_check"] == "button"
            )
            and (self.cfg["recover"] or self.cfg["smart_fallback"])
        ):
            prior = buttons
            name, buttons = s.event_options(rescue=True)
            if prior and buttons:
                old = min(prior, key=lambda k: prior[k][1])
                new = min(buttons, key=lambda k: buttons[k][1])
                if re.search("[a-z]{2}", old) and old != new:
                    return Action("wait", reason)
            s.smart_event_key = ("rescue", name, tuple(sorted(buttons.items())))
            caption, reason = self.smart.event_choice(name, buttons, True, rescue=True)
            if caption is not None:
                reason += " · OCR 2"
        if caption is None:
            return Action("wait", reason)
        return Action("event", reason, buttons[caption], "option")

    def route_action(self, s, elapsed=0):
        options, selected = s.route()
        if not options:
            if (
                self.smart
                and self.cfg["recover"]
                and elapsed >= 5
                and selected is not None
                and s.selected_route_ready(selected)
            ):
                state = s.map_state()
                s.details["smart_state"] = (state.hp, state.progress, state.ore)
                return Action(
                    "route",
                    "Smart · đi theo ô SELECT hiện tại",
                    (1160, 655),
                    ("selected", selected),
                    1.8,
                )
            return WAIT
        if self.smart:
            state = s.map_state()
            (kind, x, y), reason, scores = self.smart.route(options, selected, state)
            alternatives = " / ".join(f"{LABEL[k]} {scores[k]}" for k, _, _ in options)
            info = f"Smart · {reason} · {state.summary()} · {alternatives}"
            s.details["smart_state"] = (state.hp, state.progress, state.ore)
            if abs(y - selected) > 36:
                return Action("pick", f"Chọn {LABEL[kind]} · {info}", (x, y), kind)
            return Action(
                "route", f"Vào {LABEL[kind]} · {info}", (1160, 655), kind, 1.8
            )
        order = ["boss"] + self.cfg["routes"] + ["rest", "help"]
        kind, x, y = min(
            options, key=lambda v: (order.index(v[0]), abs(v[2] - selected))
        )
        if abs(y - selected) > 36:
            return Action("pick", "Chọn " + LABEL[kind], (x, y), kind)
        return Action("route", "Vào " + LABEL[kind], (1160, 655), kind, 1.8)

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
        # Daily limits are shared within each tab. Never persist them across sessions.
        pending = [
            k
            for k in self.queue
            if k not in self.maxed
            and k not in self.skipped
            and k[:2] not in self.daily_empty
        ]
        if not pending:
            return Action("done", f"Hết lựa chọn · còn {ore} Ore", (1164, 664), ore, 2)
        if not s.multiplier_ready():
            return Action("max", "Đổi hệ số mua sang MAX", (1242, 124))
        group = s.tab(SIDE)
        if group is None:
            return Action("wait", "Tune-up · chưa rõ nhóm vật phẩm")
        tab = 0 if group == 2 else s.tab(TOP if group == 0 else TOP[:3])
        if tab is None:
            return Action("wait", "Tune-up · chưa rõ tab")
        s.details.update(group=GROUPS[group], tab=tab)
        for key in pending:
            section, sub, slot = map(int, key)
            if group != section:
                return Action("section", "Mở " + GROUPS[section], SIDE[section], key)
            if section == 0 and sub >= 2 and tab != sub and s.daily_locked(TOP[sub]):
                return Action("skip_item", "Locked · " + ITEMS[key], value=key)
            if tab != sub:
                return Action(
                    "tab", "Chọn " + ITEMS[key].split(" · ")[0], TOP[sub], key
                )
            state, button = s.item_state(slot)
            s.details.update(item=key, item_state=state)
            if state == "unknown":
                return Action("wait", "Chưa xác nhận được nút mua · " + ITEMS[key])
            if state == "active" and button:
                return Action(
                    "buy", f"{ITEMS[key]} · có {ore} Ore", button, (key, ore), 2.2
                )
            # Only group consecutive, visible Daily rows. The entire action
            # (including balance and states) must agree on two frames.
            if section == 0 and state in ("disabled", "unavailable"):
                batch = [(key, state)]
                for other in self.queue[self.queue.index(key) + 1 :]:
                    if other in self.skipped or other in self.maxed:
                        continue
                    if other[:2] != key[:2]:
                        break
                    other_state, _ = s.item_state(int(other[2]))
                    if other_state not in ("disabled", "unavailable"):
                        break
                    batch.append((other, other_state))
                exhausted = s.daily_exhausted() is True and all(
                    s.item_state(i)[0] in ("disabled", "unavailable")
                    for i in range(6 if sub < 2 else 1)
                )
                return Action(
                    "skip_item",
                    "Không mua được · " + ITEMS[key],
                    exhausted_tab=key[:2] if exhausted else "",
                    value=key,
                    delay=0.05,
                    daily_batch=tuple(batch),
                )
            return Action(
                "skip_item",
                ("LvMAX · " if state == "LvMAX" else "Không mua được · ") + ITEMS[key],
                value=key,
                delay=0.05,
            )
        return Action("done", f"Hết lựa chọn · còn {ore} Ore", (1164, 664), ore, 2)

    def commit(self, a, screen=None):
        if self.smart and a.code in ("dismiss_notice", "close_notice", "retry"):
            # External overlays cannot consume a pending Event/Prepare lock.
            return
        if self.smart:
            if a.code in (
                "start",
                "route",
                "complete",
                "results",
                "login",
                "event",
                "battle_end",
            ):
                self.smart.option_sent = a.code == "event" and a.value == "option"
                self.smart.before_battle = (
                    self.smart.current if a.code == "battle_end" else None
                )
            if a.code in (
                "start",
                "complete",
                "results",
                "login",
                "event",
                "battle_end",
            ):
                self.smart.current = State()
            elif a.code == "route":
                data = screen.details.get("smart_state") if screen is not None else None
                self.smart.current = State(*data) if data else State()
        if a.code == "close_auto":
            self.entry = "auto"
            self.auto_used = True
            self.visible_team = (
                screen.team_sample(visible_only=True) if screen else None
            )
        elif a.code == "prepare":
            self.entry = "prepare"
        elif a.code == "recover_home":
            self.entry = "home"
            self.home_used = True
        elif self.entry == "home" and a.code == "quest":
            self.entry = "quest"
        elif self.entry == "quest" and a.code == "maze":
            self.entry = "lobby"
        elif a.code in ("back", "returned", "start", "complete", "login"):
            self.entry = None
            self.verified = False
        if a.code in ("start", "complete", "login"):
            self.exploring = a.code == "start"
            self.home_used = self.auto_used = False
            self.visible_team = None
        if a.code == "start" and screen is not None:
            self.team = screen.team_sample()
        self.reward_closed = a.code in ("relic_obtained", "close_result")
        self.close_retried = a.code == "close_result"
        self.dismissed_panel = (
            screen.panel_sample(popup=True)
            if screen is not None and a.code == "relic_obtained"
            else None
        )
        if a.code == "event" and a.value == "next":
            self.next_retried = self.next_point is not None
            self.next_point = a.point
        else:
            self.next_point = None
            self.next_retried = False
        self.next_panel = (
            screen.panel_sample()
            if screen is not None and a.code == "event" and a.value == "next"
            else None
        )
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
            if a.exhausted_tab:
                self.daily_empty.add(a.exhausted_tab)
            self.skipped.add(a.value)
            self.skipped.update(key for key, _ in a.daily_batch)
            if (
                a.value in ITEMS
                and a.value[0] != "0"
                and a.title.startswith("LvMAX · ")
            ):
                self.maxed[a.value] = [11, time.time() + 86400]
        if a.code in ("complete", "discard", "start"):
            self.pending_quit = False
        if a.code == "done":
            self.pending_quit = True
            self.finishing = True
        if a.code == "start":
            self.started_here = True
        if a.code == "complete":
            if self.started_here:
                self.runs += 1
                self.earned += self.reward or 0
            else:
                self.resumed += 1
            self.started_here = False
            self.reward = self.last_purchase = self.choice = None
            self.verified = True
            self.finishing = False
            self.skipped.clear()
            self.maxed = {
                k: [ttl, expiry]
                for k, (ttl, expiry) in self.maxed.items()
                if expiry > time.time()
            }
