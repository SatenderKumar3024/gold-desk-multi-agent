"""Immutable market, report and order contracts in USD per troy ounce."""

from typing import Annotated, Literal, Self
from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    AwareDatetime,
    PositiveFloat,
    model_validator,
)

Unit = Annotated[float, Field(ge=0, le=1)]
Score = Annotated[float, Field(ge=-1, le=1)]
Side = Literal["BUY", "SELL", "HOLD"]
Text = Annotated[str, Field(min_length=1)]


class Model(BaseModel):
    model_config = ConfigDict(
        extra="forbid", frozen=True, allow_inf_nan=False, str_strip_whitespace=True
    )


class Bar(Model):
    time: AwareDatetime
    open: PositiveFloat
    high: PositiveFloat
    low: PositiveFloat
    close: PositiveFloat
    volume: PositiveFloat

    @model_validator(mode="after")
    def range_check(self) -> Self:
        if (
            not self.low
            <= min(self.open, self.close)
            <= max(self.open, self.close)
            <= self.high
        ):
            raise ValueError("inverted OHLC")
        return self


class Feed(Model):
    asof: AwareDatetime


class Prices(Feed):
    spot: tuple[Bar, ...] = Field(min_length=21)
    gc: tuple[Bar, ...] = Field(min_length=21)
    spread: Annotated[float, Field(ge=0)]


class Story(Model):
    time: AwareDatetime
    headline: Text
    tone: Score


class News(Feed):
    stories: tuple[Story, ...] = Field(min_length=1)


class Event(Model):
    time: AwareDatetime
    name: Literal["CPI", "NFP", "FOMC", "PCE"]
    high: bool


class Calendar(Feed):
    events: tuple[Event, ...] = Field(min_length=1)


class MacroPoint(Model):
    time: AwareDatetime
    dxy: PositiveFloat
    tips: float
    treasury: float


class Macro(Feed):
    series: tuple[MacroPoint, ...] = Field(min_length=21)
    central_bank_tonnes: float


class ETF(Feed):
    gld_tonnes: float


class Snapshot(Feed):
    version: Literal["1.0"] = "1.0"
    prices: Prices
    news: News
    calendar: Calendar
    macro: Macro
    etf: ETF


class Report(Model):
    role: Text
    confidence: Unit
    rationale: Text
    sources: tuple[Text, ...] = Field(min_length=1)
    invalidations: tuple[Text, ...] = Field(min_length=1)
    bias: Side


class NewsReport(Report):
    sentiment: Score
    events: tuple[Event, ...]
    risk: Literal["HIGH", "LOW"]
    windows: tuple[tuple[AwareDatetime, AwareDatetime], ...]


class Rule(Model):
    name: Text
    status: Literal["CLEAR", "WARNING", "BREACHED"]
    reason: Text


class RedReport(Report):
    rules: tuple[Rule, ...] = Field(min_length=1)


class QuantReport(Report):
    alpha: float
    expected_return: float
    volatility: Annotated[float, Field(ge=0)]
    correlation: Score
    p_value: Unit


class ProbabilityReport(Report):
    up: Unit
    down: Unit
    flat: Unit
    intervals: tuple[tuple[Unit, Unit], tuple[Unit, Unit], tuple[Unit, Unit]]
    trend_probability: Unit
    brier: Annotated[float, Field(ge=0, le=2)]

    @model_validator(mode="after")
    def distribution(self) -> Self:
        p = (self.up, self.down, self.flat)
        if abs(sum(p) - 1) > 1e-9 or any(
            not a <= v <= b for v, (a, b) in zip(p, self.intervals)
        ):
            raise ValueError("invalid posterior")
        return self


class PriceReport(Report):
    support: PositiveFloat
    resistance: PositiveFloat
    entry: PositiveFloat
    stop: PositiveFloat
    target: PositiveFloat
    zone_radius: PositiveFloat
    atr: PositiveFloat


class Memo(Model):
    side: Side
    entry: PositiveFloat
    stop: PositiveFloat
    target: PositiveFloat
    win: Unit
    loss: Unit
    flat: Unit
    ev: float
    rr: PositiveFloat
    size: Annotated[int, Field(ge=0)]
    kelly: Unit
    var95: Annotated[float, Field(ge=0)]
    stop_atr: PositiveFloat
    agreement: Unit
    rationale: Text


class Account(Model):
    equity: PositiveFloat = 100000
    daily_loss: Annotated[float, Field(ge=0)] = 0
    drawdown: Unit = 0
    exposure: Annotated[float, Field(ge=0)] = 0
