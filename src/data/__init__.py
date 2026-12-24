"""Read all controls with strict field types and fail on unknown settings."""

from pathlib import Path
import yaml
from src.schemas import Model, Pos, Unit
from pydantic import Field, ConfigDict, model_validator


class Config(Model):
    model_config = ConfigDict(strict=True)
    index: int = Field(ge=30)
    max_age: Pos
    live_enabled: bool
    require_approval: bool
    minutes: Pos
    spread: Pos
    volatility: Pos
    usd_pct: Pos
    real_bp: Pos
    risk: Unit
    kelly_cap: Unit
    max_oz: int = Field(gt=0)
    daily_loss: Unit
    drawdown: Unit
    exposure: Pos
    slippage: float = Field(ge=0)
    var_limit: Pos
    confidence: Unit
    agreement: Unit
    rr: Pos
    min_atr: Pos
    max_atr: Pos
    first_touch: bool
    horizon: int = Field(ge=1)
    paths: int = Field(ge=100)
    drift_errors: float = Field(ge=0)
    basis_jump: Pos
    max_positions: int = Field(ge=1)

    @model_validator(mode="after")
    def ordered(self):
        if self.min_atr > self.max_atr:
            raise ValueError("inverted ATR bounds")
        return self


def config() -> Config:
    values = {}
    for name in ("settings", "risk_limits", "gates", "redlines", "first_touch"):
        values.update(yaml.safe_load(Path("config", name + ".yaml").read_text()))
    return Config(**values)
