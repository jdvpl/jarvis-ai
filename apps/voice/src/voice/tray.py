"""System-tray entry point — runs PTT silently with a tray icon.

Launch via pythonw.exe so no console appears. Right-click the icon to view
the log or quit. Stdout/stderr are redirected to logs/voice.log.
"""

from __future__ import annotations

import logging
import subprocess
import sys
import threading
from pathlib import Path

import pystray
from PIL import Image, ImageDraw
from pynput import keyboard

from .config import settings
from .main import PushToTalk, _resolve_key

LOG_PATH = Path(__file__).resolve().parents[4] / "logs" / "voice.log"


class _StreamToLog:
    def __init__(self, level: int) -> None:
        self._level = level

    def write(self, msg: str) -> None:
        msg = msg.strip()
        if msg:
            logging.log(self._level, msg)

    def flush(self) -> None:
        pass


def _setup_logging() -> None:
    LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(message)s",
        handlers=[logging.FileHandler(LOG_PATH, encoding="utf-8", mode="a")],
    )
    sys.stdout = _StreamToLog(logging.INFO)  # type: ignore[assignment]
    sys.stderr = _StreamToLog(logging.ERROR)  # type: ignore[assignment]


def _make_icon(active: bool = False) -> Image.Image:
    img = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    color = (0, 220, 100, 255) if active else (40, 160, 255, 255)
    d.ellipse((6, 6, 58, 58), fill=color)
    d.ellipse((22, 22, 42, 42), fill=(20, 20, 30, 255))
    return img


def main() -> None:
    _setup_logging()
    logging.info("[tray] JARVIS voice starting (hotkey=%s)", settings.ptt_hotkey)

    ptt = PushToTalk()
    threading.Thread(target=ptt.worker, daemon=True).start()

    trigger = _resolve_key(settings.ptt_hotkey)
    state = {"pressed": False, "icon": None}  # type: ignore[var-annotated]

    def on_press(key) -> None:  # noqa: ANN001
        if key == trigger and not state["pressed"]:
            state["pressed"] = True
            ptt.start_recording()
            icon = state["icon"]
            if icon is not None:
                icon.icon = _make_icon(active=True)

    def on_release(key) -> None:  # noqa: ANN001
        if key == trigger and state["pressed"]:
            state["pressed"] = False
            ptt.stop_recording()
            icon = state["icon"]
            if icon is not None:
                icon.icon = _make_icon(active=False)

    listener = keyboard.Listener(on_press=on_press, on_release=on_release)
    listener.start()

    def on_open_log(icon, item) -> None:  # noqa: ANN001
        subprocess.Popen(["notepad.exe", str(LOG_PATH)])

    def on_quit(icon, item) -> None:  # noqa: ANN001
        logging.info("[tray] exit requested")
        listener.stop()
        icon.stop()

    menu = pystray.Menu(
        pystray.MenuItem(
            f"JARVIS — mantén {settings.ptt_hotkey.upper()} para hablar",
            lambda i, x: None,
            enabled=False,
        ),
        pystray.MenuItem("Ver log", on_open_log),
        pystray.MenuItem("Salir", on_quit),
    )

    icon = pystray.Icon("jarvis", _make_icon(), "JARVIS", menu)
    state["icon"] = icon
    icon.run()


if __name__ == "__main__":
    main()
