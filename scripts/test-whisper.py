"""Smoke test: carga el modelo de Whisper en la GPU y verifica.

Si falla con error de cuDNN/cublas, necesitas instalar cuDNN 9.x para Windows
desde https://developer.nvidia.com/cudnn-downloads (o copiar las DLLs en PATH).
"""

import time

from voice.config import settings
from voice.stt import _get_model


def main() -> None:
    print(f"[test] cargando {settings.whisper_model} en {settings.whisper_device} ({settings.whisper_compute_type})…")
    t0 = time.perf_counter()
    model = _get_model()
    elapsed = time.perf_counter() - t0
    print(f"[test] cargado en {elapsed:.1f}s")
    print(f"[test] modelo listo: {type(model).__name__}")
    print("[test] OK")


if __name__ == "__main__":
    main()
