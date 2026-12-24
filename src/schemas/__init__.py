"""Immutable contracts for feeds, role-specific views, reports and decision arithmetic."""

from typing import Annotated, Literal
from pydantic import BaseModel, ConfigDict, Field, AwareDatetime, model_validator
from math import isclose

Unit = Annotated[float, Field(ge=0, le=1)]
Pos = Annotated[float, Field(gt=0)]
Text = Annotated[str, Field(min_length=1)]
Side = Literal["BUY", "SELL", "HOLD"]
Role = Literal["news_event", "macro_redlines", "quant", "probability", "price_action"]


class Model(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid", allow_inf_nan=False)


class Bar(Model):
    time: AwareDatetime
    open: Pos
    high: Pos
    low: Pos
    close: Pos
    volume: Pos

    @model_validator(mode="after")
    def coherent(self):
        if (
            not self.low
            <= min(self.open, self.close)
            <= max(self.open, self.close)
            <= self.high
            or self.high == self.low
        ):
            raise ValueError("invalid range")
        return self


class Prices(Model):
    spot: tuple[Bar, ...] = Field(min_length=21)
    gc: tuple[Bar, ...] = Field(min_length=21)
    spread: float = Field(ge=0)


class Macro(Model):
    dxy: tuple[Pos, ...] = Field(min_length=21)
    tips: tuple[float, ...] = Field(min_length=21)
    treasury: float
    buying_tonnes: float


class Event(Model):
    name: Text
    time: AwareDatetime
    high: bool = Field(strict=True)


class Story(Model):
    time: AwareDatetime
    headline: Text
    sentiment: float = Field(ge=-1, le=1)


class NewsView(Model):
    asof: AwareDatetime
    news: tuple[Story, ...] = Field(min_length=1)
    calendar: tuple[Event, ...] = Field(min_length=1)
    buying_tonnes: float
    gld_tonnes: float


class View(Model):
    spot: tuple[Bar, ...] = Field(min_length=21)


class Factors(View):
    macro: Macro
    gc: tuple[Bar, ...]


class Lines(Factors):
    calendar: tuple[Event, ...]
    asof: AwareDatetime
    spread: float


class Snapshot(Model):
    version: Literal["1.0"] = "1.0"
    asof: AwareDatetime
    prices: Prices
    macro: Macro
    news: tuple[Story, ...] = Field(min_length=1)
    calendar: tuple[Event, ...] = Field(min_length=1)
    gld_tonnes: float


class Report(Model):
    role: Role
    vote: Side
    confidence: Unit
    rationale: Text
    sources: tuple[Text, ...] = Field(min_length=1)
    invalidation: tuple[Text, ...] = Field(min_length=1)


class News(Report):
    sentiment: float = Field(ge=-1, le=1)
    events: tuple[Event, ...]
    risk: Literal["HIGH", "NORMAL"]
    windows: tuple[tuple[AwareDatetime, AwareDatetime], ...]


class Rule(Model):
    name: Text
    status: Literal["CLEAR", "WARNING", "BREACHED"]
    reason: Text


class Red(Report):
    rules: tuple[Rule, ...] = Field(min_length=1)


class Quant(Report):
    alpha: float
    expected_return: float
    volatility: float = Field(ge=0)
    correlation: float = Field(ge=-1, le=1)
    p_value: Unit


class Odds(Model):
    up: Unit
    down: Unit
    flat: Unit

    @model_validator(mode="after")
    def simplex(self):
        if not isclose(self.up + self.down + self.flat, 1, abs_tol=1e-10):
            raise ValueError("probabilities must sum to one")
        return self


class Probability(Report):
    odds: Odds
    trend: Unit
    range_bound: Unit
    intervals: tuple[tuple[Unit, Unit], tuple[Unit, Unit], tuple[Unit, Unit]]
    brier: float = Field(ge=0, le=2)

    @model_validator(mode="after")
    def posterior(self):
        if not isclose(self.trend + self.range_bound, 1):
            raise ValueError("invalid regime probability")
        for bounds, p in zip(
            self.intervals, (self.odds.up, self.odds.down, self.odds.flat)
        ):
            if not bounds[0] <= p <= bounds[1]:
                raise ValueError("interval excludes estimate")
        return self


class Price(Report):
    support: Pos
    resistance: Pos
    atr: Pos
    entry: Pos
    stop: Pos
    target: Pos
    zones: tuple[tuple[float, float], ...]


class Numbers(Model):
    ev: float
    rr: float
    size: int = Field(ge=0)
    kelly: Unit
    var95: float = Field(ge=0)
    stop_atr: float


class Memo(Numbers):
    action: Side
    entry: Pos
    stop: Pos
    target: Pos
    odds: Odds
    agreement: Unit
    rationale: Text


class Account(Model):
    equity: Pos = 100000
    peak: Pos = 100000
    day_open: Pos = 100000
    exposure: float = Field(ge=0, default=0)
    positions: int = Field(ge=0, default=0)


class Touch(Model):
    target: Unit
    stop: Unit
    timeout: Unit
    ev: float
    drift: float = Field(ge=0)
    observed_drift: float

    @model_validator(mode="after")
    def complete(self):
        if not isclose(self.target + self.stop + self.timeout, 1, abs_tol=1e-9):
            raise ValueError("outcomes must sum to one")
        return self
