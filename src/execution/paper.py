"""Paper brackets. Entries use the decision close with explicit friction."""


def order(m):
    return dict(
        symbol="XAUUSD",
        side=m.action,
        oz=m.size,
        entry=m.entry,
        stop=m.stop,
        target=m.target,
        status="PAPER_FILLED",
    )


def touch(o, bar):
    """Return the first bracket line reached in this bar, or None. Ties go to the stop."""
    sign = 1 if o["side"] == "BUY" else -1
    low, high = (bar.low, bar.high) if sign == 1 else (bar.high, bar.low)
    if sign * (bar.open - o["stop"]) <= 0:
        price, why = bar.open, "gap stop"
    elif sign * (bar.open - o["target"]) >= 0:
        price, why = o["target"], "opening target"
    elif sign * (low - o["stop"]) <= 0:
        price, why = o["stop"], "stop"
    elif sign * (high - o["target"]) >= 0:
        price, why = o["target"], "target"
    else:
        return None
    return price, why


def settle(o, bar, cost, last="time exit"):
    """Close at a touched line, otherwise at this bar's close."""
    sign = 1 if o["side"] == "BUY" else -1
    price, why = touch(o, bar) or (bar.close, last)
    return dict(
        exit=price,
        reason=why,
        pnl=round((sign * (price - o["entry"]) - cost) * o["oz"], 2),
        cost_per_oz=cost,
    )
