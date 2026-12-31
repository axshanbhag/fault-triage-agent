"""The two read-only tools the agent may call."""

import json
from dataclasses import asdict

from triage.faults import find_faults, load_rows, window

MAX_ROWS = 50


def build_tools(log_path):
    """Return the tools by name. Ollama reads each docstring to describe the tool."""
    rows = load_rows(log_path)

    def list_faults() -> str:
        """List every fault detected in the telemetry log."""
        return json.dumps([asdict(f) for f in find_faults(rows)])

    def read_window(start_s: float, end_s: float) -> str:
        """Read raw telemetry rows between two times in seconds.

        Args:
            start_s: first time to include
            end_s: last time to include
        """
        picked = window(rows, float(start_s), float(end_s))
        if len(picked) > MAX_ROWS:
            return f"Error: {len(picked)} rows is too many. Ask for a shorter window."
        return json.dumps(picked)

    return {"list_faults": list_faults, "read_window": read_window}
