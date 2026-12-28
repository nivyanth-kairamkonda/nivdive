"""Executes approved actions. Uses pyautogui if installed;
otherwise runs in dry-run mode and only logs what would happen."""

import subprocess
import time
import webbrowser

from .actions import Action


class Executor:
    def __init__(self, dry_run: bool = True):
        self.dry_run = dry_run
        self._gui = None
        if not dry_run:
            try:
                import pyautogui  # optional dependency

                pyautogui.FAILSAFE = True  # slam mouse to corner to abort
                self._gui = pyautogui
            except ImportError:
                self.dry_run = True

    def run(self, action: Action) -> str:
        if self.dry_run:
            return f"[dry-run] would {action.describe()}"
        handler = getattr(self, f"_do_{action.kind}", None)
        if handler is None:
            return f"no handler for {action.kind}"
        return handler(**action.params)

    # --- handlers (only reached when dry_run is False) ---
    def _do_wait(self, seconds=1):
        time.sleep(min(float(seconds), 30))
        return f"waited {seconds}s"

    def _do_move_mouse(self, x, y):
        self._gui.moveTo(x, y, duration=0.25)
        return f"moved to ({x}, {y})"

    def _do_click(self, x, y, button="left"):
        self._gui.click(x, y, button=button)
        return f"clicked ({x}, {y})"

    def _do_double_click(self, x, y):
        self._gui.doubleClick(x, y)
        return f"double-clicked ({x}, {y})"

    def _do_scroll(self, amount=3, direction="down"):
        clicks = int(amount) * (-1 if direction == "down" else 1)
        self._gui.scroll(clicks)
        return f"scrolled {direction} {amount}"

    def _do_type_text(self, text=""):
        self._gui.typewrite(str(text), interval=0.02)
        return f"typed {len(str(text))} chars"

    def _do_press_key(self, key="enter"):
        self._gui.press(key)
        return f"pressed {key}"

    def _do_hotkey(self, keys=None):
        self._gui.hotkey(*(keys or []))
        return f"hotkey {'+'.join(keys or [])}"

    def _do_open_url(self, url=""):
        webbrowser.open(url)
        return f"opened {url}"

    def _do_open_app(self, name=""):
        subprocess.Popen([name])
        return f"launched {name}"

    def _do_run_command(self, command=""):
        result = subprocess.run(
            command, shell=True, capture_output=True, text=True, timeout=30
        )
        return (result.stdout or result.stderr).strip()[:500]

    def _do_screenshot(self, path="screenshot.png"):
        self._gui.screenshot(path)
        return f"saved {path}"
