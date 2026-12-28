"""Planners turn a task into a list of Actions.

- RulePlanner: built-in, offline, understands simple commands.
- LLMPlanner: optional — asks any OpenAI-compatible API to plan,
  using only your own API key from the environment.
"""

import json
import os
import re
import urllib.request

from .actions import Action

SYSTEM_PROMPT = """You plan computer actions. Reply with ONLY a JSON list.
Each item: {"kind": "...", "params": {...}, "reason": "..."}
Allowed kinds: screenshot, wait, move_mouse, click, double_click, scroll,
type_text, press_key, hotkey, open_app, open_url, run_command.
Prefer the fewest, safest actions. Never propose deleting files."""


class RulePlanner:
    """Offline planner for simple, predictable tasks."""

    def plan(self, task: str) -> list[Action]:
        t = task.strip().lower()
        if m := re.match(r"open (https?://\S+|www\.\S+|\S+\.(?:com|in|org|net|io|dev|ai)\b\S*)", t):
            url = m.group(1)
            if not url.startswith("http"):
                url = "https://" + url
            return [Action("open_url", {"url": url}, "user asked to open a site")]
        if m := re.match(r"open (\w[\w .+-]*)$", t):
            return [Action("open_app", {"name": m.group(1).strip()})]
        if m := re.match(r"type (.+)$", task.strip(), re.IGNORECASE):
            return [Action("type_text", {"text": m.group(1)})]
        if m := re.match(r"search (?:for )?(.+)$", t):
            query = m.group(1).replace(" ", "+")
            return [Action("open_url", {"url": f"https://www.google.com/search?q={query}"})]
        if t in ("screenshot", "take a screenshot"):
            return [Action("screenshot", {})]
        if m := re.match(r"wait (\d+) ?s", t):
            return [Action("wait", {"seconds": int(m.group(1))})]
        return []


class LLMPlanner:
    """Plans with an OpenAI-compatible chat API (bring your own key)."""

    def __init__(self, model=None, base_url=None, api_key=None):
        self.model = model or os.environ.get("NIVDIVE_MODEL", "gpt-4o-mini")
        self.base_url = (base_url or os.environ.get(
            "NIVDIVE_BASE_URL", "https://api.openai.com/v1")).rstrip("/")
        self.api_key = api_key or os.environ.get("OPENAI_API_KEY", "")

    def available(self) -> bool:
        return bool(self.api_key)

    def plan(self, task: str) -> list[Action]:
        if not self.available():
            return []
        body = json.dumps({
            "model": self.model,
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": task},
            ],
            "temperature": 0,
        }).encode()
        request = urllib.request.Request(
            f"{self.base_url}/chat/completions",
            data=body,
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self.api_key}",
            },
        )
        with urllib.request.urlopen(request, timeout=60) as response:
            data = json.load(response)
        text = data["choices"][0]["message"]["content"]
        text = re.sub(r"^```(?:json)?|```$", "", text.strip(), flags=re.MULTILINE)
        items = json.loads(text)
        return [
            Action(item["kind"], item.get("params", {}), item.get("reason", ""))
            for item in items
        ]
