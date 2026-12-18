"""Experimental local policy. No Qt, ADB, OCR or writes to Classic settings."""

import re
from dataclasses import dataclass

RULESET = "S2"
# Weights express preferences, not probabilities or verified game rewards.
WEIGHTS = {
    "safe": {"battle": 80, "event": 55, "risky": 30, "unknown": 5},
    "balanced": {"battle": 60, "event": 65, "risky": 75, "unknown": 50},
    "ore": {"battle": 60, "event": 80, "risky": 75, "unknown": 65},
}
BASE = {"rest": 15, "help": 10, "shop": 0, "boss": 25}
CAUTIOUS = {"rest": 105, "battle": 70, "event": 50, "risky": 15, "unknown": 5}
EARLY, LATE = 0.35, 0.70
EARLY_BONUS = 20
HEALTH_MARGIN = 3  # Account for the finite length of the five HP bars.
EVENTS = {
    "acid": ("take ore", "escape"),
    "wings": ("risk it", "leave"),
    "big fish": ("drink", "leave"),
    "barter": ("trade relics", "refuse"),
}
EVENT_EXITS = ("leave", "refuse", "decline")
# Classic may cost in-run resources, but cannot opt into ending the run
# or spending premium currency. Match words, not fragments such as "ore" in "explore".
PROTECTED_CHOICE = re.compile(
    r"\b(?:quit|retreat|abandon|surrender|forfeit|withdraw|give up|gems?|diamonds?|"
    r"premium|purchase|buy|resign|exit|end|finish|leave (?:the )?(?:run|maze|dive|quest))\b"
)


@dataclass(frozen=True)
class State:
    hp: int | None = None  # lowest observed bar, approximate percent
    progress: tuple[int, int] | None = None
    ore: int | None = None

    def summary(self):
        progress = f"{self.progress[0]}/{self.progress[1]}" if self.progress else "?"
        hp = "?" if self.hp is None else f"~{self.hp}%"
        ore = "?" if self.ore is None else str(self.ore)
        return f"HP {hp} · {progress} · Ore {ore}"


class SmartPolicy:
    def __init__(self, cfg):
        self.fallback = cfg["smart_fallback"]
        self.recover = cfg["recover"]
        self.mode = "safe" if cfg["smart_overnight"] else cfg["smart_mode"]
        self.hp_floor = cfg["smart_hp"]
        self.reserve = cfg["smart_ore"]
        self.current = State()
        self.option_sent = False
        self.before_battle = None

    def reason(self, state):
        if state.hp is not None and state.hp <= self.hp_floor + HEALTH_MARGIN:
            return "HP thấp"
        if state.ore is not None and state.ore >= self.reserve:
            return "Giữ Ore"
        if None in (state.hp, state.progress, state.ore):
            return "Thiếu số liệu"
        current, limit = state.progress
        if current / limit >= LATE:
            return "Cuối lượt"
        return ""

    def route(self, options, selected, state):
        reason = self.reason(state)
        scores = BASE | WEIGHTS[self.mode]
        if reason:
            scores.update(CAUTIOUS)
            if reason not in ("HP thấp", "Thiếu số liệu"):
                scores["rest"] = BASE["rest"]
        elif self.mode == "ore" and state.progress[0] / state.progress[1] <= EARLY:
            scores["unknown"] += EARLY_BONUS
        # Only choose among the current SELECT column. Never infer a Boss turn.
        choice = max(options, key=lambda v: (scores[v[0]], -abs(v[2] - selected)))
        return choice, reason or self.mode, scores

    def relic(self, cards, tags):
        # Use only visible descriptions. Never treat an Ore cost as a reward.
        combat = self.mode == "safe" or bool(
            self.reason(self.before_battle or self.current)
        )
        order = ("speed", "atk", "ore") if combat else ("ore", "speed", "atk")
        ranked = []
        for i, ((title, desc), tag) in enumerate(zip(cards, tags)):
            if not title.strip() and not desc.strip():
                continue
            effect = re.sub(r"\s+", " ", desc.lower())
            name = re.sub("[^a-z]", "", title.lower())
            if re.search(
                r"\b(loses?|losing|lost|costs?|spends?|reduces?|decreases?|less)\b.{0,36}\bore\b|\bore\b.{0,18}\b(decreases?|reduced|lost)\b",
                effect,
            ):
                continue
            if tag == "ore" and not re.search(
                r"(?:collect|obtain|gain|more).{0,45}ore", effect
            ):
                tag = None
            # K07/K08: prefer the clear battle bonus over a shop-dependent card.
            conditional = name == "tatsumiyacore"
            rank = order.index(tag) if tag in order else len(order)
            ranked.append((rank, conditional, i, tag))
        if not ranked:
            return None
        _, _, i, tag = min(ranked)
        return i, tag

    def event(self, name):
        # Only called with the verified English title AND the exact pair of labels.
        if name not in EVENTS:
            return None
        if name == "barter" or self.mode == "safe" or self.reason(self.current):
            return EVENTS[name][1]
        if name == "wings" and self.mode != "ore":
            return "leave"
        return EVENTS[name][0]

    def event_choice(self, name, buttons, standard_layout, *, rescue=False):
        """Return the chosen caption and a log reason. Never log raw OCR."""
        if not (1 <= len(buttons) <= 4 if rescue else 2 <= len(buttons) <= 3):
            return None, "Smart · chưa xác nhận hàng lựa chọn Event"
        if name in EVENTS and set(buttons) == set(EVENTS[name]):
            caption = self.event(name)
            return caption, f"Smart · {name.title()} → {caption.title()}"
        if self.recover or self.fallback:
            for caption in EVENT_EXITS:
                if caption in buttons:
                    return caption, f"Smart · Event → {caption.title()}"
        if not self.fallback:
            return None, "Smart · Event chưa có quy tắc, dự phòng Classic tắt"
        first = min(buttons, key=lambda k: buttons[k][1])
        if not standard_layout or not re.search("[a-z]{2}", first):
            return None, "Smart · chưa xác nhận hàng lựa chọn Event"
        if (
            name == "barter"
            or first == "trade relics"
            or PROTECTED_CHOICE.search(first)
        ):
            return None, "Smart · bị chặn bởi bảo vệ Event"
        return first, "Smart · Event → Classic"
