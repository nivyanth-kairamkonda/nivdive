"""The agent loop: plan -> validate -> approve -> execute -> log."""

import json
from datetime import datetime, timezone
from pathlib import Path

from .actions import Action, Risk, validate
from .executor import Executor
from .planner import LLMPlanner, RulePlanner


class Agent:
    def __init__(self, dry_run=True, auto_approve_safe=True, log_path=None):
        self.executor = Executor(dry_run=dry_run)
        self.auto_approve_safe = auto_approve_safe
        self.log_path = Path(log_path) if log_path else None
        self.rule_planner = RulePlanner()
        self.llm_planner = LLMPlanner()

    def plan(self, task: str) -> list[Action]:
        """Rules first (fast, offline); LLM only if rules can't handle it."""
        actions = self.rule_planner.plan(task)
        if actions:
            return actions
        return self.llm_planner.plan(task)

    def needs_approval(self, action: Action) -> bool:
        if action.risk is Risk.RISKY:
            return True
        if action.risk is Risk.NORMAL:
            return not self.auto_approve_safe
        return False

    def run_task(self, task: str, approve=None) -> list[dict]:
        """Run one task. `approve(action) -> bool` decides approvals;
        default is to deny anything that needs approval."""
        approve = approve or (lambda action: False)
        results = []
        for action in self.plan(task):
            entry = {"task": task, "action": action.describe(),
                     "risk": action.risk.value}
            error = validate(action)
            if error:
                entry["result"] = f"blocked: {error}"
            elif self.needs_approval(action) and not approve(action):
                entry["result"] = "skipped: not approved"
            else:
                entry["result"] = self.executor.run(action)
            entry["at"] = datetime.now(timezone.utc).isoformat()
            results.append(entry)
            self._log(entry)
        return results

    def _log(self, entry: dict) -> None:
        if self.log_path:
            with self.log_path.open("a", encoding="utf-8") as f:
                f.write(json.dumps(entry) + "\n")
