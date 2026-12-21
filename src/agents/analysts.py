"""Deterministic research analysts; no orders, network calls or future bars.

Scores and probabilities are illustrative heuristics, not calibrated forecasts.
Each analyst receives only its relevant immutable feed.
"""
from datetime import timedelta
from math import sqrt
from statistics import mean, pstdev
from src.agents.base_agent import direction, metadata
from src.schemas.models import (
    NewsReport, RedReport, Rule, QuantReport, ProbabilityReport, PriceReport,
    News, Calendar, Prices, Macro, ETF,
)


def news_agent(news: News, calendar: Calendar) -> NewsReport:
    sentiment = mean(s.tone for s in news.stories)
    windows = tuple((e.time - timedelta(minutes=30), e.time + timedelta(minutes=30))
                    for e in calendar.events if e.high)
    high = any(a <= news.asof <= b for a, b in windows)
    return NewsReport(**metadata("news", direction(sentiment), abs(sentiment),
        "Mean supplied headline tone; high-impact event window check",
        ("news.stories", "calendar.events"), "headline or calendar changes"),
        sentiment=sentiment, events=calendar.events, risk="HIGH" if high else "LOW",
        windows=windows)


def red_agent(prices: Prices, calendar: Calendar) -> RedReport:
    high = any(e.high and abs((e.time - prices.asof).total_seconds()) <= 1800
               for e in calendar.events)
    wide = prices.spread > 1.0
    rules = (Rule(name="spread", status="BREACHED" if wide else "CLEAR",
                  reason="Illustrative maximum spread: 1 USD/oz"),
             Rule(name="event", status="BREACHED" if high else "CLEAR",
                  reason="High-impact event within 30 minutes"))
    return RedReport(**metadata("red", "HOLD", 1.0,
        "Deterministic veto checks; not a directional vote",
        ("prices.spread", "calendar.events"), "spread or event window changes"),
        rules=rules)


def returns(values):
    return [b / a - 1 for a, b in zip(values, values[1:])]


def quant_agent(prices: Prices, macro: Macro) -> QuantReport:
    r = returns([b.close for b in prices.spot])
    d = returns([b.dxy for b in macro.series])
    if len(r) != len(d):
        raise ValueError("unaligned returns")
    mr, md = mean(r), mean(d)
    vr, vd = pstdev(r), pstdev(d)
    corr = mean((a-mr)*(b-md) for a,b in zip(r,d))/(vr*vd) if vr and vd else 0.0
    corr = max(-1.0, min(1.0, corr))
    alpha = mr
    return QuantReport(**metadata("quant", direction(alpha),
        min(1.0, abs(mr)/(vr+1e-12)),
        "Mean hourly return and population volatility; p-value 1 is conservative placeholder, not inference",
        ("prices.spot", "macro.series"), "return distribution changes"),
        alpha=alpha, expected_return=mr, volatility=vr, correlation=corr, p_value=1.0)


def probability_agent(prices: Prices) -> ProbabilityReport:
    r = returns([b.close for b in prices.spot])
    # Laplace-smoothed empirical frequencies; flat threshold one basis point.
    counts = [1, 1, 1]
    for x in r:
        counts[0 if x > 0.0001 else 1 if x < -0.0001 else 2] += 1
    up, down, flat = (n/sum(counts) for n in counts)
    # Full bounds reflect absence of a fitted uncertainty model.
    # Rolling one-step multiclass Brier score, using only preceding observations.
    prior = [1, 1, 1]
    errors = []
    for x in r:
        k = 0 if x > 0.0001 else 1 if x < -0.0001 else 2
        errors.append(sum((n/sum(prior) - int(i == k))**2 for i,n in enumerate(prior)))
        prior[k] += 1
    return ProbabilityReport(**metadata("probability", direction(up-down),
        abs(up-down), "Smoothed historical frequencies, not calibrated forecasts; full uncertainty bounds",
        ("prices.spot",), "frequency distribution changes"),
        up=up, down=down, flat=flat, intervals=((0,1),(0,1),(0,1)),
        trend_probability=up+down, brier=mean(errors))


def price_agent(prices: Prices) -> PriceReport:
    bars = prices.spot
    entry = bars[-1].close
    tr = [max(b.high-b.low, abs(b.high-a.close), abs(b.low-a.close))
          for a,b in zip(bars,bars[1:])]
    atr = max(mean(tr[-14:]), 0.000001)
    support = min(b.low for b in bars[-20:])
    resistance = max(b.high for b in bars[-20:])
    bias = direction(entry-mean(b.close for b in bars[-20:]))
    sign = -1 if bias == "SELL" else 1
    distance = min(atr, entry/4)
    return PriceReport(**metadata("price", bias,
        min(1.0, abs(entry-mean(b.close for b in bars[-20:]))/atr),
        "Close versus 20-bar mean; 14-bar ATR; illustrative 1:2 stop/target",
        ("prices.spot",), "price structure changes"),
        support=support, resistance=resistance, entry=entry,
        stop=entry-sign*distance, target=entry+sign*2*distance,
        zone_radius=atr/2, atr=atr)
