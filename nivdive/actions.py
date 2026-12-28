"""Typed actions the agent can propose. Every action is validated
before it can run, and risky actions require human approval."""

from dataclasses import dataclass, field
from enum import Enum


class Risk(Enum):
    SAFE = "safe"          # read-only / harmless
    NORMAL = "normal"      # reversible, everyday
    RISKY = "risky"        # hard to undo — always needs approval


@dataclass
class Action:
    kind: str
    params: dict = field(default_factory=dict)
    reason: str = ""

    @property
    def risk(self) -> Risk:
        return RISK_TABLE.get(self.kind, Risk.RISKY)

    def describe(self) -> str:
        args = ", ".join(f"{k}={v!r}" for k, v in self.params.items())
        return f"{self.kind}({args})" + (f" — {self.reason}" if self.reason else "")


RISK_TABLE = {
    "screenshot": Risk.SAFE,
    "wait": Risk.SAFE,
    "move_mouse": Risk.SAFE,
    "click": Risk.NORMAL,
    "double_click": Risk.NORMAL,
    "scroll": Risk.NORMAL,
    "type_text": Risk.NORMAL,
    "press_key": Risk.NORMAL,
    "open_app": Risk.NORMAL,
    "open_url": Risk.NORMAL,
    "hotkey": Risk.RISKY,       # e.g. ctrl+alt+del, cmd+q
    "run_command": Risk.RISKY,  # shell — never auto-approved
    "delete_file": Risk.RISKY,
}

# Hard blocks: never executed, even with approval.
BLOCKED_HOTKEYS = {
    ("ctrl", "alt", "delete"),
    ("cmd", "q"),
    ("alt", "f4"),
}

BLOCKED_COMMAND_WORDS = {"rm", "del", "format", "shutdown", "mkfs", "dd"}


def validate(action: Action) -> str | None:
    """Return an error message, or None if the action is allowed."""
    if action.kind not in RISK_TABLE:
        return f"unknown action kind: {action.kind}"
    if action.kind == "hotkey":
        keys = tuple(str(k).lower() for k in action.params.get("keys", []))
        if keys in BLOCKED_HOTKEYS:
            return f"blocked hotkey: {'+'.join(keys)}"
    if action.kind == "run_command":
        cmd = str(action.params.get("command", "")).strip()
        first = cmd.split()[0].lower() if cmd else ""
        if first in BLOCKED_COMMAND_WORDS:
            return f"blocked command: {first}"
    if action.kind in ("click", "double_click", "move_mouse"):
        for axis in ("x", "y"):
            value = action.params.get(axis)
            if not isinstance(value, (int, float)) or value < 0:
                return f"{action.kind} needs a non-negative {axis}"
    return None
