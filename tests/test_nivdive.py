import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from nivdive.actions import Action, Risk, validate
from nivdive.agent import Agent
from nivdive.planner import RulePlanner


def test_rule_planner_open_url():
    actions = RulePlanner().plan("open youtube.com")
    assert actions[0].kind == "open_url"
    assert actions[0].params["url"] == "https://youtube.com"


def test_rule_planner_search():
    actions = RulePlanner().plan("search python tutorials")
    assert "q=python+tutorials" in actions[0].params["url"]


def test_blocked_hotkey():
    action = Action("hotkey", {"keys": ["alt", "f4"]})
    assert validate(action) is not None


def test_blocked_command():
    action = Action("run_command", {"command": "rm -rf /"})
    assert validate(action) is not None


def test_risky_needs_approval():
    agent = Agent(dry_run=True)
    action = Action("run_command", {"command": "echo hi"})
    assert action.risk is Risk.RISKY
    assert agent.needs_approval(action)


def test_dry_run_does_not_execute():
    agent = Agent(dry_run=True)
    results = agent.run_task("open example.com")
    assert "dry-run" in results[0]["result"]


def test_unknown_task_plans_nothing():
    assert RulePlanner().plan("make me a sandwich") == []
