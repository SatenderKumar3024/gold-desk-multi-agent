"""Gate 4 recomputes every hard threshold even if the manager ignores a warning."""

from src.agents import lines
from src.agents.macro_redlines import rules
from src.risk.limits import exposures


def check(m, s, a, c):
    blocked = [x.name for x in rules(lines(s), c) if x.status == "BREACHED"]
    if blocked:
        raise ValueError("blocked by " + ", ".join(blocked))
    worst = exposures(m, a, c, s.prices.spread + 2 * c.slippage)
    return f"planned stopped loss USD {worst:.2f}"
