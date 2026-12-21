"""Paper proposals only. See docs/portfolio.md for units and assumptions."""

import asyncio
from datetime import datetime
from math import floor, isfinite

from src.agents.analysts import (
    news_agent,
    price_agent,
    probability_agent,
    quant_agent,
    red_agent,
)
from src.schemas.models import (
    Account,
    Memo,
    Model,
    NewsReport,
    PriceReport,
    ProbabilityReport,
    QuantReport,
    RedReport,
    Snapshot,
)


class Reports(Model):
    news: NewsReport
    red: RedReport
    quant: QuantReport
    probability: ProbabilityReport
    price: PriceReport


def analyze(s: Snapshot) -> Reports:
    return Reports(
        news=news_agent(s.news, s.calendar),
        red=red_agent(s.prices, s.calendar),
        quant=quant_agent(s.prices, s.macro),
        probability=probability_agent(s.prices),
        price=price_agent(s.prices),
    )


def quarter_kelly(outcomes: tuple[tuple[float, float], ...], risk: float) -> float:
    """Maximize expected log growth over fractions of equity at risk."""
    scaled = [(p, payoff / risk) for p, payoff in outcomes]
    if sum(p * x for p, x in scaled) <= 0:
        return 0.0
    lo, hi = 0.0, 1.0
    for _ in range(48):
        mid = (lo + hi) / 2
        if sum(p * x / (1 + mid * x) for p, x in scaled) > 0:
            lo = mid
        else:
            hi = mid
    return lo / 4


def propose(reports: Reports, account: Account, spread: float) -> Memo:
    """Evaluate the price analyst's candidate against all independent reports."""
    if not isfinite(spread) or spread < 0:
        raise ValueError("invalid spread")
    price, prob = reports.price, reports.probability
    side = price.bias
    sign = -1 if side == "SELL" else 1
    risk = sign * (price.entry - price.stop)
    reward = sign * (price.target - price.entry)
    if side == "HOLD":
        risk, reward = abs(risk), abs(reward)
    if min(risk, reward) <= 0:
        raise ValueError("invalid stop or target for side")

    votes = (reports.news, reports.quant, prob, price)
    agreement = sum(v.bias == side for v in votes) / len(votes)
    win, loss = (prob.down, prob.up) if sign < 0 else (prob.up, prob.down)
    worst = risk + spread
    outcomes = ((loss, -worst), (prob.flat, -spread), (win, reward - spread))
    ev = sum(p * payoff for p, payoff in outcomes)
    kelly = quarter_kelly(outcomes, worst)
    # Smallest loss whose cumulative probability reaches 95%.
    var = max(0.0, spread - reward)
    if win < 0.95:
        var = spread if win + prob.flat >= 0.95 else worst

    equity = account.equity
    remaining = max(0.0, equity * 0.02 - account.daily_loss)
    capacity = max(0.0, equity - account.exposure)
    size = floor(
        min(
            equity * min(0.005, kelly) / worst,
            remaining / worst,
            capacity / price.entry,
        )
    )
    reasons = [r.name for r in reports.red.rules if r.status == "BREACHED"]
    if not {"spread", "event"} <= {r.name for r in reports.red.rules}:
        reasons.append("incomplete red review")
    if spread > 1:
        reasons.append("wide spread")
    if reports.news.risk == "HIGH":
        reasons.append("high event risk")
    if side == "HOLD" or agreement < 0.75:
        reasons.append("no directional consensus")
    if ev <= 0:
        reasons.append("nonpositive net EV")
    if account.drawdown >= 0.10:
        reasons.append("drawdown limit")
    if not size:
        reasons.append("insufficient risk or exposure budget")
    if reasons:
        size = 0

    return Memo(
        side="HOLD" if reasons else side,
        entry=price.entry,
        stop=price.stop,
        target=price.target,
        win=win,
        loss=loss,
        flat=prob.flat,
        ev=ev,
        rr=reward / risk,
        size=size,
        kelly=kelly,
        var95=size * var,
        stop_atr=risk / price.atr,
        agreement=agreement,
        rationale=f"{side} scenario, {agreement:.0%} agreement. "
        + (", ".join(reasons) if reasons else "Paper proposal only"),
    )


def evaluate(snapshot: Snapshot, account: Account) -> Memo:
    """Use a single G0-validated snapshot for reports and costs."""
    return propose(analyze(snapshot), account, snapshot.prices.spread)


async def demo() -> None:
    from src.data.replay import config
    from src.mcp_client.client import fetch
    from src.observability.audit import Audit

    cfg = config("settings")
    audit = Audit()
    try:
        clock = datetime.fromisoformat(cfg["asof"])
        snapshot = await fetch(39, clock, cfg["max_age_seconds"], audit)
        reports = analyze(snapshot)
        account = Account()
        memo = propose(reports, account, snapshot.prices.spread)
        audit.log("reports", reports=reports.model_dump(mode="json"))
        audit.log("proposal", account=account.model_dump(), memo=memo.model_dump())
        print(memo.model_dump_json(indent=2))
    finally:
        audit.close()


if __name__ == "__main__":
    asyncio.run(demo())
