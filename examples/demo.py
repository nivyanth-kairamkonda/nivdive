"""Demo: plan a few tasks in dry-run mode. Run from repo root:
    python examples/demo.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from nivdive.agent import Agent

agent = Agent(dry_run=True)
for task in ["open youtube.com", "search best python projects", "screenshot"]:
    print(f"\nTask: {task}")
    for entry in agent.run_task(task):
        print(" ", entry["result"])
