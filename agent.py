"""Ask a local model why faults happened:  python agent.py data/sample_log.csv"""

import sys

from ollama import chat

from triage.loop import run_agent
from triage.tools import build_tools

MODEL = "qwen3:4b"


if __name__ == "__main__":
    log_path = sys.argv[1] if len(sys.argv) > 1 else "data/sample_log.csv"
    print(run_agent(chat, build_tools(log_path), MODEL))
