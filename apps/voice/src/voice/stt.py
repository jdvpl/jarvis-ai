"""Whisper STT — record while PTT held, transcribe on release."""

from __future__ import annotations

import asyncio
from concurrent.futures import ThreadPoolExecutor

import numpy as np
from faster_whisper import WhisperModel

from .config import settings

_executor = ThreadPoolExecutor(max_workers=1)
_model: WhisperModel | None = None


def _get_model() -> WhisperModel:
    global _model
    if _model is None:
        print(f"[stt] loading whisper {settings.whisper_model} on {settings.whisper_device}…")
        _model = WhisperModel(
            settings.whisper_model,
            device=settings.whisper_device,
            compute_type=settings.whisper_compute_type,
        )
    return _model


async def transcribe(audio: np.ndarray) -> str:
    def _run() -> str:
        model = _get_model()
        segments, info = model.transcribe(
            audio.astype(np.float32),
            language=None,  # auto-detect (Spanish / English)
            vad_filter=True,
            beam_size=1,
        )
        text = " ".join(s.text for s in segments).strip()
        if info.language and text:
            print(f"[stt] detected={info.language} prob={info.language_probability:.2f}")
        return text

    loop = asyncio.get_running_loop()
    return await loop.run_in_executor(_executor, _run)
