from __future__ import annotations

from pathlib import Path

PROMPTS_DIR = Path(__file__).resolve().parents[4] / "prompts"


def load(name: str) -> str:
    return (PROMPTS_DIR / name).read_text(encoding="utf-8")


def system_prompt() -> str:
    return f"{load('persona.jarvis.md')}\n\n---\n\n{load('planner.system.md')}"
