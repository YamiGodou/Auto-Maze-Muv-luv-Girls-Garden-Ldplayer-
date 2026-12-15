"""Estimates based only on local events. No clocks or counters shared across profiles."""


class Metrics:
    def __init__(self):
        self.started = None
        self.last_run = self.total_time = 0.0
        self.completed = self.ore = 0
        self.attempts = self.battles = self.quick = self.failures = 0
        self.waiting = False

    def record(self, pilot, action, elapsed, now):
        """Called before commit. Elapsed excludes pauses, now is monotonic wall time."""
        code = action.code
        if code == "start" and self.started is None:
            self.started = elapsed
        if code == "complete":
            if self.started is not None:
                self.last_run = elapsed - self.started
                self.total_time += self.last_run
                self.completed += 1
                self.ore += pilot.reward or 0
            self.started = None
        if code == "skip":
            self.waiting = True
            self.attempts += 1
        if self.waiting and code in (
            "battle_end",
            "results",
            "complete",
            "route",
            "start",
        ):
            self.waiting = False
            self.battles += 1
            # The game exposes no acknowledgement. Report only an estimate.
            if code in ("battle_end", "results") and now - pilot.last_skip <= 8:
                self.quick += 1
                return "quick"
            return "unconfirmed"
        return None

    def snapshot(self):
        return {
            "last_run": self.last_run,
            "average": self.total_time / self.completed if self.completed else 0,
            "runs_hour": 3600 * self.completed / self.total_time
            if self.total_time
            else 0,
            "ore_hour": 3600 * self.ore / self.total_time if self.total_time else 0,
            "skip_attempts": self.attempts,
            "skip_battles": self.battles,
            "quick": self.quick,
            "misses": self.failures,
        }
