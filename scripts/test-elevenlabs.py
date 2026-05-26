"""Smoke test: sintetiza una frase con la voz configurada y la reproduce."""

import numpy as np
import sounddevice as sd

from voice.config import settings
from voice.tts import _synthesize, _client, _TTS_SAMPLE_RATE


def main() -> None:
    text = "Buenas tardes, señor. Soy JARVIS. Todos los sistemas funcionan correctamente."
    print(f"[test] voz={settings.elevenlabs_voice_id} modelo={settings.elevenlabs_model}")
    print(f"[test] sintetizando: {text}")
    pcm = _synthesize(_client(), text)
    print(f"[test] audio recibido: {len(pcm)} bytes")
    samples = np.frombuffer(pcm, dtype=np.int16)
    sd.play(samples, samplerate=_TTS_SAMPLE_RATE, blocking=True)
    print("[test] OK")


if __name__ == "__main__":
    main()
