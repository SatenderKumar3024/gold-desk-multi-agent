"""Deterministic account-level budget checks, including projected stopped loss."""


def exposures(m, a, c, cost):
    if m.size <= 0 or m.size > c.max_oz or m.stop <= 0 or m.stop == m.entry:
        raise ValueError("invalid stop or size")
    if a.positions >= c.max_positions:
        raise ValueError("position already open")
    worst = m.size * (abs(m.entry - m.stop) + cost)
    if worst > a.equity * c.risk + 1e-8:
        raise ValueError("trade budget")
    if a.day_open - a.equity + worst >= a.day_open * c.daily_loss:
        raise ValueError("daily loss")
    if a.peak - a.equity + worst >= a.peak * c.drawdown:
        raise ValueError("drawdown")
    if a.exposure + m.size * m.entry > c.exposure:
        raise ValueError("gross exposure")
    if m.var95 > c.var_limit:
        raise ValueError("VaR limit")
    return worst
