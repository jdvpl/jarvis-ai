from __future__ import annotations

from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

_ROOT = Path(__file__).resolve().parents[4]


class VoiceSettings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=_ROOT / ".env",
        extra="ignore",
    )

    elevenlabs_api_key: str
    elevenlabs_voice_id: str
    elevenlabs_model: str = "eleven_flash_v2_5"

    whisper_model: str = "large-v3"
    whisper_device: str = "cpu"
    whisper_compute_type: str = "int8"

    orchestrator_url: str = "http://localhost:8000"
    session_id: str = "default"

    sample_rate: int = 16000
    ptt_hotkey: str = "f9"


settings = VoiceSettings()  # type: ignore[call-arg]
