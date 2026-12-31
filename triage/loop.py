"""The agent loop: ask the model, run the tools it requests, repeat."""

INSTRUCTIONS = (
    "You investigate faults in simulated vehicle telemetry. "
    "First call list_faults. Then call read_window for each fault, starting 45 seconds before it began, to see what changed first. "
    "Then explain the likely cause, quoting the values you relied on. "
    "Say so when the data does not show a cause."
)

MAX_TURNS = 10


def run_agent(chat, tools, model):
    messages = [
        {"role": "system", "content": INSTRUCTIONS},
        {"role": "user", "content": "Triage this log."},
    ]
    for _ in range(MAX_TURNS):
        reply = chat(model=model, messages=messages, tools=list(tools.values())).message
        messages.append(reply)
        if not reply.tool_calls:
            return reply.content
        for call in reply.tool_calls:
            name = call.function.name
            print(f"[tool] {name} {dict(call.function.arguments)}")
            try:
                result = tools[name](**call.function.arguments)
            except (KeyError, TypeError, ValueError) as error:
                result = f"Error: bad tool call: {error}"
            messages.append({"role": "tool", "tool_name": name, "content": result})
    return "Stopped: the agent reached its turn limit."
