"""Per-session input guard. Only confirmed game milestones clear a cycle."""

from collections import deque

LAUNCHERS = frozenset(
    {
        "com.android.launcher3",
        "com.android.launcher",
        "com.ldmnq.launcher3",
        "com.ldplayer.launcher",
    }
)


def backoff(failures):
    return min(60, 2 ** min(6, failures))


class Watchdog:
    def __init__(self):
        self.history = deque(maxlen=64)
        self.step = -1
        self.next_sent = None
        self.retries = 0
        self.next_retry = 0
        self.popup = None
        self.popup_time = None
        self.blocked = None
        self.exit_sample = self.exit_time = None

    @staticmethod
    def key(action):
        # Ignore localized logs, tentative HP readings and coordinate jitter.
        if action.code in ("section", "tab"):
            return action.code, (action.point, action.value)
        if action.code in ("event", "skip_item", "scroll", "select", "pick", "leave"):
            return action.code, action.value
        return action.code, None

    def advance(self, action, details, debit):
        if action.code == "complete":
            self.step = -1
        elif action.code in ("route", "pick"):
            state = details.get("smart_state")
            step = state[1][0] if state and state[1] else None
            if step is None or step <= self.step:
                return
            self.step = step
        elif not debit:
            return
        self.history.clear()
        self.retries = self.next_retry = 0
        self.popup = self.popup_time = self.blocked = None
        self.exit_sample = self.exit_time = None

    def allows(self, action, now, screen=None, recover=False):
        if action.code == "retry":
            return now >= self.next_retry
        if not action.point or action.code in ("skip", "scroll", "buy"):
            # Existing battle, distance and balance guards govern these.
            return True
        key = self.key(action)
        history = list(self.history)
        if key == ("event", "next") and key in history:
            if not (
                recover
                and history[-1] == key
                and history.count(key) == 1
                and self.next_sent
                and screen is not None
            ):
                return False
            when, point, sample = self.next_sent
            return (
                now - when >= 15
                and action.point == point
                and screen.same_panel(sample)
                and screen.details.get("event_pink", 0) > 0.55
                and screen.details.get("event_next", 0) >= 0.85
            )
        if action.code == "leave" and key in history:
            # Never reopen A → B → A. A missed exit may be retried once,
            # after two fresh matching frames and a check against the tap.
            return (
                recover
                and history[-1] == key
                and history.count(key) == 1
                and self.exit_time is not None
                and now - self.exit_time >= 4
                and screen is not None
                and screen.same_panel(self.exit_sample)
            )
        if (
            history
            and history[-1] == key
            and action.code not in ("max", "section", "tab")
        ):
            return False
        if action.code in ("dismiss_notice", "close_notice") and key in history:
            return False
        for n in range(2, len(history) // 2 + 1):
            if key == history[-n] and history[-2 * n : -n] == history[-n:]:
                return False
        return history[-16:].count(key) < 3

    def sent(self, action, now, screen):
        if action.code == "retry":
            self.retries += 1
            self.next_retry = now + (
                10 if self.retries == 1 else 60 if self.retries == 2 else 300
            )
            return
        if action.code == "event" and action.value == "next":
            self.next_sent = (now, action.point, screen.panel_sample())
        if action.code == "dismiss_notice":
            self.popup = screen.panel_sample(popup=True)
            self.popup_time = now
        if action.code == "leave":
            self.exit_sample = screen.panel_sample()
            self.exit_time = now
        else:
            self.exit_sample = self.exit_time = None
        if action.code not in ("skip", "scroll"):
            self.history.append(self.key(action))
        self.blocked = None


class TransitionGuard:
    """Track a single pending navigation, independent of localized action text."""

    def __init__(self):
        self.key = self.sample = None
        self.count = 0
        self.sent_at = 0

    @staticmethod
    def identity(action):
        if action.code in ("route", "battle_end", "done", "buff", "results"):
            return action.code
        if action.code == "event" and action.value == "option":
            return "option"
        return None

    def pending(self, action):
        return self.key is not None and self.key == self.identity(action)

    def ready(self, action, now, screen):
        if not self.pending(action):
            return True
        if self.key == "option" or self.count >= 3:
            return False
        return now - self.sent_at >= (
            5 if self.count == 1 else 12
        ) and screen.same_panel(self.sample)

    def sent(self, action, now, screen):
        key = self.identity(action)
        self.count = self.count + 1 if key and key == self.key else 1
        self.key = key
        self.sent_at = now
        self.sample = screen.panel_sample() if key else None
