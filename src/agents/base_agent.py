"""Shared persona metadata and deterministic vote convention."""

from pathlib import Path
from src.schemas import Side


def persona(role: str) -> str:
    return Path("prompts", role + ".md").read_text().strip()


def direction(value: float, band: float = 0) -> Side:
    return "BUY" if value > band else "SELL" if value < -band else "HOLD"
