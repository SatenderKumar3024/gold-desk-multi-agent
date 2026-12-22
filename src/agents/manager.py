"""Draft a cost-adjusted scenario memo, with veto authority reserved to gates."""

from math import floor
from src.schemas import Memo, Side
from .base_agent import persona


def capped_kelly(
    win: float, loss: float, flat: float, rr: float, friction: float, cap: float
) -> float:
    """Maximize expected log growth under the three hypothetical payoffs."""
    if rr <= 0 or win * rr <= loss + flat * friction or cap == 0:
        return 0.0

    def slope(f):
        return (
            win * rr / (1 + rr * f)
            - loss / (1 - f)
            - flat * friction / (1 - friction * f)
        )

    if cap < 1 and slope(cap) >= 0:
        return cap
    lo, hi = 0.0, cap
    for _ in range(52):
        mid = (lo + hi) / 2
        if slope(mid) > 0:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def synthesize(reports, c, account, history, spread):
    persona("manager")
    p = reports["price_action"]
    odds = reports["probability"].odds
    totals = dict(BUY=0.0, SELL=0.0, HOLD=0.0)
    reasons = []
    for key, r in reports.items():
        hits, count = history.get(key, (0, 0))
        w = (hits + 2) / (count + 4) * r.confidence
        if key == "macro_redlines":
            w = 0.0
        else:
            totals[r.vote] += w
        reasons.append(f"{key} [{r.vote}, weight {w:.3f}] {r.rationale}")
    side: Side = "BUY" if totals["BUY"] > totals["SELL"] else "SELL"
    agreement = totals[side] / sum(totals.values()) if sum(totals.values()) else 0
    win, loss = (odds.up, odds.down) if side == "BUY" else (odds.down, odds.up)
    if agreement < c.agreement or agreement <= 0.5 or side != p.vote or win <= loss:
        side = "HOLD"
        reasons.append("Insufficient majority or inconsistent chart and odds")
    cost = spread + 2 * c.slippage
    risk = abs(p.entry - p.stop) + cost
    reward = abs(p.target - p.entry) - cost
    ev = win * reward - loss * risk - odds.flat * cost
    rr = reward / risk
    kelly = capped_kelly(win, loss, odds.flat, rr, cost / risk, c.kelly_cap)
    size = (
        min(c.max_oz, floor(account.equity * min(c.risk, kelly) / risk))
        if side != "HOLD"
        else 0
    )
    return Memo(
        action=side,
        entry=p.entry,
        stop=p.stop,
        target=p.target,
        odds=odds,
        agreement=agreement,
        rationale="\n".join(reasons),
        ev=ev,
        rr=rr,
        size=size,
        kelly=kelly,
        var95=1.644853627 * reports["quant"].volatility * p.entry * size,
        stop_atr=abs(p.entry - p.stop) / p.atr,
    )
