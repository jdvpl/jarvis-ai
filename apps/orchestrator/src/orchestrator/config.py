from __future__ import annotations

from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

_ROOT = Path(__file__).resolve().parents[4]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=_ROOT / ".env",
        extra="ignore",
    )

    anthropic_api_key: str
    anthropic_model: str = "claude-sonnet-4-6"

    database_url: str = "postgresql://jarvis:jarvis@localhost:5432/jarvis"

    brave_search_api_key: str | None = None

    jarvis_workspace: Path = Path.home() / "jarvis-workspace"

    max_tool_calls_per_turn: int = 8
    max_turn_seconds: int = 60
    history_turns: int = 20

    @property
    def workspace(self) -> Path:
        self.jarvis_workspace.mkdir(parents=True, exist_ok=True)
        return self.jarvis_workspace.resolve()


settings = Settings()  # type: ignore[call-arg]
