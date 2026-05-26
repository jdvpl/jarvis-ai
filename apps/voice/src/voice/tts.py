"""ElevenLabs TTS — chunk text into sentences, play as it arrives.

Streaming-by-sentence keeps perceived latency low: the user hears the first
sentence while the next is still synthesizing.
"""

from __future__ import annotations

import asyncio
import re

import numpy as np
import sounddevice as sd
from elevenlabs.client import ElevenLabs

from .config import settings

_SENTENCE_RE = re.compile(r"(.+?[.!?](?:\s|$)|.+$)", re.DOTALL)
_TTS_SAMPLE_RATE = 22050


def _client() -> ElevenLabs:
    return ElevenLabs(api_key=settings.elevenlabs_api_key)


def split_sentences(text: str) -> list[str]:
    return [m.group(0).strip() for m in _SENTENCE_RE.finditer(text) if m.group(0).strip()]


def _synthesize(client: ElevenLabs, chunk: str) -> bytes:
    audio = client.text_to_speech.convert(
        voice_id=settings.elevenlabs_voice_id,
        model_id=settings.elevenlabs_model,
        text=chunk,
        output_format="pcm_22050",
    )
    return b"".join(audio)


async def speak(text: str) -> None:
    chunks = split_sentences(text)
    if not chunks:
        return
    client = _client()
    loop = asyncio.get_running_loop()
    for chunk in chunks:
        pcm = await loop.run_in_executor(None, _synthesize, client, chunk)
        samples = np.frombuffer(pcm, dtype=np.int16)
        sd.play(samples, samplerate=_TTS_SAMPLE_RATE, blocking=True)
