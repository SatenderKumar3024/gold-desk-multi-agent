"""Role contract and common report metadata. Prompts are descriptive policies."""

from pathlib import Path
from typing import Any
from src.schemas.models import Side


def direction(value: float) -> Side:
    return "BUY" if value > 0 else "SELL" if value < 0 else "HOLD"


def metadata(
    role: str,
    bias: Side,
    confidence: float,
    why: str,
    sources: tuple[str, ...],
    invalidate: str,
) -> dict[str, Any]:
    return dict(
        role=role,
        bias=bias,
        confidence=confidence,
        rationale=why,
        sources=sources,
        invalidations=(invalidate, "snapshot superseded"),
    )


def prompt(role: str) -> str:
    return (Path(__file__).resolve().parents[2] / "prompts" / f"{role}.md").read_text()
