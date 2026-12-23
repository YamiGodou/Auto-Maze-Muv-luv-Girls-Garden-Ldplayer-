"""Per-profile measurements. Only confirmed game actions contribute balances."""

import csv
from collections import deque
from datetime import datetime
from pathlib import Path
from tempfile import NamedTemporaryFile

EXTRA_FIELDS = ["strategy", "routes", "relics", "hybrid_buttons"]


def append_run(path, row):
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists() and "result" in row:
        with path.open(encoding="utf-8-sig", newline="") as source:
            reader = csv.reader(source)
            header = next(reader, None)
            missing = list(row)[len(header or []) :]
            if (
                header
                and header + missing == list(row)
                and missing in (["result"], EXTRA_FIELDS, ["result", *EXTRA_FIELDS])
            ):
                with NamedTemporaryFile(
                    "w", dir=path.parent, delete=False, encoding="utf-8", newline=""
                ) as tmp:
                    writer = csv.writer(tmp)
                    writer.writerow(list(row))
                    for record in reader:
                        if len(record) != len(header):
                            raise ValueError("Incomplete run history")
                        writer.writerow(
                            record
                            + ["unknown" if key == "result" else "" for key in missing]
                        )
                source.close()

                Path(tmp.name).replace(path)
    with path.open("a+", encoding="utf-8", newline="") as stream:
        stream.seek(0)
        header = next(csv.reader(stream), None)
        writer = csv.DictWriter(stream, fieldnames=list(row))
        if header is None:
            writer.writeheader()
        elif header != list(row):
            raise ValueError("Incompatible run history")
        writer.writerow(row)


def recent_runs(path, limit=200):
    if not path.exists():
        return []
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(reversed(deque(csv.DictReader(stream), maxlen=limit)))


class Metrics:
    def __init__(self, save=None):
        self.save = save
        self.last_run = self.total_time = 0.0
        self.timed = self.completed = self.ore = self.measured = 0
        self.measured_seconds = 0.0
        self.attempts = self.battles = self.quick = self.failures = 0
        self.waiting = False
        self.recoveries = self.popups = self.wait_seconds = 0
        self.started = self.active = None
        self.phase = None
        self.last_tick = None
        self.pending_entry = 0

    def observe(self, now, phase):
        """Account for elapsed intervals, including pauses and interrupted runs."""
        if self.active is not None:
            dt = max(0, now - self.last_tick)
            if self.phase == "wait":
                self.active["wait_s"] += dt
                self.wait_seconds += dt
            elif self.phase == "paused":
                self.active["paused_s"] += dt
        self.last_tick, self.phase = now, phase

    def confirm_balance(self, now, balance):
        """Freeze the first stable balance even if the tab is not yet actionable."""
        if self.active is None or balance is None:
            return
        if self.tune_start is None:
            self.tune_start = now
            self.active["settled_ore"] = balance
        self.active["last_balance"] = balance

    def recovered(self):
        self.recoveries += 1
        if self.active is None:
            self.pending_entry += 1
        else:
            self.active["recoveries"] += 1

    def finish(self, now, status):
        row = self.active
        if row is None:
            return
        self.observe(now, None)
        duration = max(0, now - self.started)
        self.timed += 1
        row.update(status=status, wall_s=round(duration, 2))
        for key in ("wait_s", "paused_s"):
            row[key] = round(row[key], 2)
        if self.tune_start is not None:
            row["tune_to_end_s"] = round(now - self.tune_start, 2)
        if status == "complete":
            self.completed += 1
            self.last_run = duration
            self.total_time += duration
            ore = row["settled_ore"]
            if ore is not None and duration > 0:
                self.measured += 1
                self.measured_seconds += duration
                self.ore += ore
                row["ore_min"] = round(60 * ore / duration, 2)
        self.active = self.started = None
        self.waiting = False
        if self.save:
            self.save(row)

    def record(self, pilot, action, now, balance=None, method=None):
        """Called once after the input is sent and before the policy commits."""
        code = action.code
        if code == "start" and self.active is None:
            self.started = self.last_tick = now
            self.tune_start = None
            self.waiting = False
            self.active = {
                "version": "0.10.1",
                "started": datetime.now().isoformat(timespec="seconds"),
                "area": pilot.cfg["area"],
                "mode": pilot.cfg["performance"],
                "status": "",
                "wall_s": None,
                "paused_s": 0,
                "wait_s": 0,
                "settled_ore": None,
                "ore_min": None,
                "results_ore": None,
                "last_balance": None,
                "tune_to_end_s": None,
                "first_buy_s": None,
                "purchases": 0,
                "maxed": 0,
                "next_taps": 0,
                "popups": 0,
                "fallback_reads": 0,
                "recoveries": self.pending_entry,
                "skip_taps": 0,
                "quick_results": 0,
                "result": "unknown",
                "strategy": "smart-" + pilot.cfg["smart_mode"]
                if pilot.smart
                else "classic",
                "routes": "",
                "relics": "",
                "hybrid_buttons": 0,
            }
            self.pending_entry = 0
        self.observe(now, None)
        if code in (
            "close_auto",
            "recover_home",
            "close_result",
            "retry",
            "dismiss_notice",
            "close_notice",
        ):
            self.recovered()
        row = self.active
        if row is not None:
            if code in ("route", "buff"):
                key = "routes" if code == "route" else "relics"
                tag = str(action.value or "unknown")
                row[key] = (row[key] + " " + tag).strip()
            # The caller only supplies balances after two consistent frames.
            if balance is not None and code in (
                "section",
                "tab",
                "max",
                "buy",
                "skip_item",
                "done",
            ):
                self.confirm_balance(now, balance)
                if pilot.last_purchase is not None and balance < pilot.last_purchase:
                    row["purchases"] += 1
                if code == "buy" and row["first_buy_s"] is None:
                    row["first_buy_s"] = round(now - self.tune_start, 2)
            if code == "skip_item" and action.title.startswith("LvMAX"):
                row["maxed"] += 1
            if code == "results":
                row["results_ore"] = action.value
            if code == "event" and action.value == "next":
                row["next_taps"] += 1
            if code == "relic_obtained":
                row["popups"] += 1
                row["fallback_reads"] += int(method in ("spacing", "backdrop"))
                self.popups += 1
            if code == "skip":
                row["skip_taps"] += 1
        if code == "skip":
            self.waiting = True
            self.attempts += 1
        outcome = None
        if self.waiting and code in (
            "battle_end",
            "results",
            "complete",
            "route",
            "start",
        ):
            self.waiting = False
            self.battles += 1
            outcome = "unconfirmed"
            if code in ("battle_end", "results") and now - pilot.last_skip <= 8:
                self.quick += 1
                if row is not None:
                    row["quick_results"] += 1
                outcome = "quick"
        if code == "complete":
            self.finish(now, "complete")
        return outcome

    def snapshot(self):
        rate = 60 * self.ore / self.measured_seconds if self.measured_seconds else None
        return {
            "last_run": self.last_run,
            "average": self.total_time / self.completed if self.completed else 0,
            "runs_hour": 3600 * self.completed / self.total_time
            if self.total_time
            else 0,
            "ore_hour": None if rate is None else rate * 60,
            "ore_min": rate,
            "measured": self.measured,
            "timed": self.timed,
            "settled": self.ore,
            "wait_seconds": self.wait_seconds,
            "recoveries": self.recoveries,
            "popups": self.popups,
            "skip_attempts": self.attempts,
            "skip_battles": self.battles,
            "quick": self.quick,
            "misses": self.failures,
        }
