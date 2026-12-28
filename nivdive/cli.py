"""Command line interface.

    python -m nivdive "open youtube.com"          # dry-run (default)
    python -m nivdive --live "type hello"         # really do it
    python -m nivdive --plan "search python"      # show plan only
"""

import argparse
import sys

from .agent import Agent


def ask_approval(action) -> bool:
    answer = input(f"Approve {action.describe()}? [y/N] ").strip().lower()
    return answer in ("y", "yes")


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="nivdive", description=__doc__)
    parser.add_argument("task", help="what you want the agent to do")
    parser.add_argument("--live", action="store_true",
                        help="actually execute (default is dry-run)")
    parser.add_argument("--plan", action="store_true", help="only show the plan")
    parser.add_argument("--log", default="nivdive-log.jsonl")
    args = parser.parse_args(argv)

    agent = Agent(dry_run=not args.live, log_path=args.log)
    actions = agent.plan(args.task)
    if not actions:
        print("I don't know how to do that yet. Try: open <site/app>, "
              "type <text>, search <query>, screenshot, wait <n>s")
        print("Or set OPENAI_API_KEY to enable LLM planning.")
        return 1
    print("Plan:")
    for action in actions:
        print(f"  [{action.risk.value}] {action.describe()}")
    if args.plan:
        return 0
    for entry in agent.run_task(args.task, approve=ask_approval):
        print(entry["result"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
