"""Gate 2 re-counts votes without accepting the manager's stated agreement."""

from math import isclose


def check(m, reports, c, history):
    if m.action == "HOLD":
        raise ValueError("manager abstained")
    if m.action != reports["price_action"].vote:
        raise ValueError("chart disagreement")
    support = total = 0.0
    for name, r in reports.items():
        if name == "macro_redlines":
            continue
        hits, n = history.get(name, (0, 0))
        w = r.confidence * (2 + hits) / (4 + n)
        total += w
        if r.vote == m.action:
            support += w
    if (
        not total
        or support <= total / 2
        or support / total < c.agreement
        or not isclose(m.agreement, support / total)
    ):
        raise ValueError("insufficient or misstated support")
    return f"{support / total:.1%} weighted support"
