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
        self.history = deque(maxlen=16)
        self.step = -1
        self.retries = 0
        self.next_retry = 0
        self.popup = None
        self.popup_time = None
        self.blocked = None

    @staticmethod
    def key(action):
        # Ignore localized logs, tentative HP readings and coordinate jitter.
        if action.code in ("section", "tab"):
            return action.code, action.point
        if action.code in ("event", "skip_item", "scroll", "select", "pick"):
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

    def allows(self, action, now):
        if action.code == "retry":
            return now >= self.next_retry
        if not action.point or action.code in ("skip", "scroll", "buy"):
            # Existing battle, distance and balance guards govern these.
            return True
        key = self.key(action)
        history = list(self.history)
        if (
            history
            and history[-1] == key
            and action.code not in ("max", "section", "tab")
        ):
            return False
        if action.code in ("dismiss_notice", "close_notice") and key in history:
            return False
        for n in range(2, min(8, len(history) // 2) + 1):
            if key == history[-n] and history[-2 * n : -n] == history[-n:]:
                return False
        return history.count(key) < 3

    def sent(self, action, now, screen):
        if action.code == "retry":
            self.retries += 1
            self.next_retry = now + (
                10 if self.retries == 1 else 60 if self.retries == 2 else 300
            )
            return
        if action.code == "dismiss_notice":
            self.popup = screen.panel_sample(popup=True)
            self.popup_time = now
        if action.code not in ("skip", "scroll"):
            self.history.append(self.key(action))
        self.blocked = None
