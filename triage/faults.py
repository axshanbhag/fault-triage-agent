"""Fault detection for simulated vehicle telemetry. No AI here: plain, testable rules."""

import csv
from dataclasses import dataclass

# signal: (raise at or above, clear at or below)
# The gap between the two stops an alert flickering near the limit (hysteresis).
LIMITS = {
    "battery_temp_c": (60.0, 55.0),
    "motor_temp_c": (110.0, 100.0),
}


@dataclass(frozen=True)
class Fault:
    signal: str
    start_s: float
    end_s: float | None  # None means still active at the end of the log
    peak: float


def load_rows(path):
    """Read a CSV log into a list of dicts of floats, in time order."""
    with open(path, newline="") as f:
        rows = [{k: float(v) for k, v in row.items()} for row in csv.DictReader(f)]
    return sorted(rows, key=lambda r: r["time_s"])


def find_faults(rows, limits=LIMITS):
    faults = []
    for signal, (raise_at, clear_at) in limits.items():
        start, peak = None, None
        for row in rows:
            value, t = row[signal], row["time_s"]
            if start is None:
                if value >= raise_at:
                    start, peak = t, value
            elif value <= clear_at:
                faults.append(Fault(signal, start, t, peak))
                start = None
            else:
                peak = max(peak, value)
        if start is not None:
            faults.append(Fault(signal, start, None, peak))
    return sorted(faults, key=lambda f: (f.start_s, f.signal))


def window(rows, start_s, end_s):
    """Rows between two times, inclusive."""
    return [r for r in rows if start_s <= r["time_s"] <= end_s]
