# Fault triage agent

An agent that investigates faults in **simulated** vehicle telemetry.

- `triage/faults.py`: fault rules with hysteresis (plain Python, no AI)
- `triage/tools.py`: two read-only tools
- `agent.py`: runs the agent on a local model (Ollama)
- `triage/loop.py`: the agent loop
- `tests/`: run without a model
- `.github/workflows/ci.yml`: lint and test on every push and pull request

## Run

Install [Ollama](https://ollama.com/download), then:

    ollama pull qwen3:4b
    python3 -m venv .venv && source .venv/bin/activate
    pip install -r requirements.txt -r requirements-dev.txt
    pytest
    python agent.py

Built with help from Claude.
