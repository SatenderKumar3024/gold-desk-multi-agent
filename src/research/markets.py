"""Artificial five-minute gold markets whose true behaviour is known.

null       no drift at all, nothing to find
fat_tails  no drift, with rare violent bars
revert     moves tend to be undone
choppy     real drift that flips direction about every hour
trend      real drift that flips about every 200 minutes

Headline tone and fund flows are drawn at random in every market, so they carry no
information. A desk that is honest should do nothing useful in the first two.
"""

from datetime import timedelta
from random import Random
from mcp_servers.calendar import get_calendar
from src.mcp_client import clock

KINDS = ("null", "fat_tails", "revert", "choppy", "trend")
FLIP = dict(choppy=1 / 12, trend=1 / 40)
BARS = 110


def tape(kind, seed):
    if kind not in KINDS:
        raise ValueError("unknown market")
    g = Random(f"{kind}-{seed}")
    price, gap, regime, tone, rows = 2640.0, 0.0, g.choice((-1, 1)), 0.6, []
    for i in range(BARS):
        noise = 0.72 * g.gauss(0, 1)
        if kind == "fat_tails":  # Student-t, three degrees of freedom, same scale
            noise /= (g.gammavariate(1.5, 1 / 1.5) * 3) ** 0.5
        drift = 0.0
        if kind in FLIP:
            regime = -regime if g.random() < FLIP[kind] else regime
            drift = 0.6 * regime
        elif kind == "revert":
            drift = -0.15 * gap
        gap += drift + noise
        if i % 14 == 0:
            tone = g.choice((0.6, -0.7))
        start, price = price, round(price + drift + noise, 2)
        spot = dict(
            time=clock(i).isoformat(),
            open=start,
            high=round(max(start, price) + abs(g.gauss(0, 0.45)) + 0.05, 2),
            low=round(min(start, price) - abs(g.gauss(0, 0.45)) - 0.05, 2),
            close=price,
            volume=g.randint(200, 900),
        )
        gc = spot | {k: round(spot[k] + 4, 2) for k in ("open", "high", "low", "close")}
        rows.append(
            dict(
                spot=spot,
                gc=gc,
                dxy=round(104 - (price - 2640) * 0.02, 4),
                tips=round(2.1 - (price - 2640) * 0.003, 5),
                spread=0.2,
                tone=tone,
            )
        )
    return rows


def provider(rows):
    """Serve one tape through the same envelope contract as the MCP tools."""

    def serve(name, i):
        window, now = rows[i - 30 : i + 1], rows[i]
        data: object
        if name == "get_prices":
            data = dict(
                spot=[r["spot"] for r in window],
                gc=[r["gc"] for r in window],
                spread=now["spread"],
            )
        elif name == "get_news":
            stamp = (clock(i) - timedelta(seconds=30)).isoformat()
            data = [dict(time=stamp, headline="Random tone", sentiment=now["tone"])]
        elif name == "get_calendar":
            data = get_calendar(i)
        elif name == "get_macro_series":
            data = dict(
                dxy=[r["dxy"] for r in window],
                tips=[r["tips"] for r in window],
                treasury=4.25,
                buying_tonnes=0.0,
            )
        else:
            data = 1.2 if now["tone"] > 0 else -1.5
        return dict(tool=name, time=now["spot"]["time"], healthy=True, data=data)

    return serve
