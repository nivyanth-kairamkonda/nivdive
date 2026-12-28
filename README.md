# NivDive 🤿

A safe, local-first **computer-use agent** in Python — my own take on
the "talk to your computer and it does things" idea, built to learn how
these agents actually work under the hood.

You give it a task in plain English. It **plans** a list of typed
actions, **validates** them against safety rules, asks for **approval**
on anything risky, then **executes** — or just shows you what it *would*
do in dry-run mode (the default).

## Why safety-first?

Computer-use agents can click anything. NivDive is built around guardrails:

- **Dry-run by default** — nothing happens until you pass `--live`
- **Risk levels** — every action is `safe`, `normal`, or `risky`;
  risky actions (shell commands, hotkeys) always need your approval
- **Hard blocks** — destructive commands (`rm`, `format`, `shutdown`…)
  and dangerous hotkeys are refused even with approval
- **Full audit log** — every action and result is appended to a JSONL log
- **Failsafe** — with pyautogui, slamming the mouse to a corner aborts

## Quick start

```bash
git clone https://github.com/nivyanth-kairamkonda/nivdive.git
cd nivdive

python -m nivdive "open youtube.com"        # dry-run: shows the plan
python -m nivdive --plan "search python"    # plan only
python examples/demo.py                     # demo tasks
```

No dependencies for dry-run. For live control:

```bash
pip install pyautogui
python -m nivdive --live "type hello world"
```

## Planners

1. **RulePlanner** (built-in, offline) — understands `open <site/app>`,
   `type <text>`, `search <query>`, `screenshot`, `wait <n>s`
2. **LLMPlanner** (optional) — set `OPENAI_API_KEY` (any
   OpenAI-compatible API via `NIVDIVE_BASE_URL` / `NIVDIVE_MODEL`) and
   harder tasks get planned by a model, still through the same
   validation + approval pipeline

## Architecture

```
task ──► Planner ──► [Action, Action, ...]
                          │
                    validate()  ──► blocked? log & skip
                          │
                    approval?   ──► risky = ask human
                          │
                    Executor    ──► dry-run log, or pyautogui
                          │
                    audit log (JSONL)
```

| File | What it does |
|---|---|
| `nivdive/actions.py` | Typed actions, risk table, hard-block validation |
| `nivdive/planner.py` | Rule-based + LLM planners |
| `nivdive/executor.py` | Dry-run / pyautogui execution |
| `nivdive/agent.py` | The plan → validate → approve → execute loop |
| `nivdive/cli.py` | Command-line interface |
| `tests/` | pytest suite for planner, validation, approvals |

## Tests

```bash
pip install pytest
pytest
```

## Roadmap

- [ ] Screenshot → vision model → click coordinates (full computer-use loop)
- [ ] Voice input (push-to-talk)
- [ ] Action replay from audit log
- [ ] Per-app permission profiles

## Author

Built by [Nivyanth Kairamkonda](https://github.com/nivyanth-kairamkonda),
2nd-year B.Tech CSE student, as a learning project. MIT licensed.
