import json
from types import SimpleNamespace as NS

from triage.faults import Fault, find_faults, load_rows, window
from triage.loop import run_agent
from triage.tools import build_tools

LIMITS = {"temp": (60.0, 55.0)}


def rows(*values):
    return [{"time_s": float(i), "temp": v} for i, v in enumerate(values)]


def test_no_fault_below_limit():
    assert find_faults(rows(40, 59.9, 40), LIMITS) == []


def test_fault_raises_and_clears():
    assert find_faults(rows(50, 60, 64, 55), LIMITS) == [Fault("temp", 1.0, 3.0, 64)]


def test_hysteresis_keeps_one_fault_near_the_limit():
    assert len(find_faults(rows(61, 59, 61, 59, 50), LIMITS)) == 1


def test_fault_still_active_at_end():
    assert find_faults(rows(50, 70), LIMITS) == [Fault("temp", 1.0, None, 70)]


def test_window_is_inclusive():
    assert [r["time_s"] for r in window(rows(1, 2, 3, 4), 1, 2)] == [1.0, 2.0]


def test_sample_log_has_both_faults():
    found = find_faults(load_rows("data/sample_log.csv"))
    assert {f.signal for f in found} == {"battery_temp_c", "motor_temp_c"}


def test_tools_answer_without_calling_a_model():
    tools = build_tools("data/sample_log.csv")
    assert len(json.loads(tools["list_faults"]())) == 2
    assert tools["read_window"](0, 120).startswith("Error")


def test_agent_runs_the_requested_tool_then_answers():
    def reply(content, tool_calls):
        return NS(message=NS(content=content, tool_calls=tool_calls))

    call = NS(function=NS(name="list_faults", arguments={}))
    replies = iter([reply("", [call]), reply("done", None)])
    seen = []

    def fake_chat(model, messages, tools):
        seen.append(list(messages))
        return next(replies)

    tools = build_tools("data/sample_log.csv")
    assert run_agent(fake_chat, tools, "fake") == "done"
    assert seen[1][-1]["role"] == "tool"
