"""Push-to-talk loop.

Hold the configured key (default F9) to record; release to transcribe and
dispatch to the orchestrator.
"""

from __future__ import annotations

import asyncio
import queue
import threading

import numpy as np
import sounddevice as sd
from pynput import keyboard

from . import client, stt, tts
from .config import settings


class PushToTalk:
    def __init__(self) -> None:
        self._frames: list[np.ndarray] = []
        self._stream: sd.InputStream | None = None
        self._jobs: queue.Queue[np.ndarray] = queue.Queue()

    def _on_audio(self, indata, frames, time_info, status):  # noqa: ANN001
        if status:
            print(f"[voice] audio status: {status}")
        self._frames.append(indata.copy().squeeze())

    def start_recording(self) -> None:
        if self._stream is not None:
            return
        self._frames = []
        self._stream = sd.InputStream(
            samplerate=settings.sample_rate,
            channels=1,
            dtype="float32",
            callback=self._on_audio,
        )
        self._stream.start()
        print("[voice] recording…")

    def stop_recording(self) -> None:
        if self._stream is None:
            return
        self._stream.stop()
        self._stream.close()
        self._stream = None
        if not self._frames:
            return
        self._jobs.put(np.concatenate(self._frames))

    async def _process(self, audio: np.ndarray) -> None:
        try:
            text = await stt.transcribe(audio)
            if not text:
                print("[voice] (nothing transcribed)")
                return
            print(f"[user] {text}")
            reply = await client.invoke(text)
            print(f"[jarvis] {reply}")
            await tts.speak(reply)
        except Exception as exc:
            print(f"[voice] error: {exc}")

    def worker(self) -> None:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        while True:
            audio = self._jobs.get()
            loop.run_until_complete(self._process(audio))


def _resolve_key(name: str):
    key = getattr(keyboard.Key, name.lower(), None)
    if key is None:
        raise SystemExit(f"unknown PTT key: {name!r} (try f9, f12, scroll_lock)")
    return key


def main() -> None:
    ptt = PushToTalk()
    threading.Thread(target=ptt.worker, daemon=True).start()

    trigger = _resolve_key(settings.ptt_hotkey)
    pressed = False

    def on_press(key):  # noqa: ANN001
        nonlocal pressed
        if key == trigger and not pressed:
            pressed = True
            ptt.start_recording()

    def on_release(key):  # noqa: ANN001
        nonlocal pressed
        if key == trigger and pressed:
            pressed = False
            ptt.stop_recording()

    with keyboard.Listener(on_press=on_press, on_release=on_release) as listener:
        print(f"[voice] hold {settings.ptt_hotkey.upper()} to talk. Ctrl+C to exit.")
        listener.join()


if __name__ == "__main__":
    main()
