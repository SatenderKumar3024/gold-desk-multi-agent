"""Draft a cost-adjusted scenario memo, with veto authority reserved to gates."""

from math import floor
from src.schemas import Memo, Side
from .base_agent import persona


def synthesize(reports, c, account, history, spread):
    persona("manager")
    p = reports["price_action"]
    odds = reports["probability"].odds
    totals = dict(BUY=0.0, SELL=0.0, HOLD=0.0)
    reasons = []
    for key, r in reports.items():
        hits, count = history.get(key, (0, 0))
        w = (hits + 2) / (count + 4) * r.confidence
        if key != "macro_redlines":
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
    kelly = min(c.kelly_cap, max(0, ev / reward)) if reward > 0 else 0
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
