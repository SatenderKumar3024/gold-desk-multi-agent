"""Walk forward one closed bar at a time. Hold to a touched line, learn after exit."""

from collections import Counter
from mcp_servers.market_data import tape
from src.execution.paper import order, settle, touch
from src.pipeline import run
from src.mcp_client import clock, mock
from src.schemas import Bar, Account
from src.agents.base_agent import direction


class Desk:
    """The simulated account, its one open bracket and each analyst's record."""

    def __init__(self, c, log, rows):
        self.c, self.log, self.rows = c, log, rows
        self.account = Account()
        self.history: dict[str, tuple[int, int]] = {}
        self.open: dict | None = None
        self.fills: list[dict] = []
        self.drawdown = 0.0

    def view(self):
        """Account as the risk gate must see it, with any open bracket included."""
        if not self.open:
            return self.account
        o = self.open["order"]
        return self.account.model_copy(
            update=dict(exposure=o["oz"] * o["entry"], positions=1)
        )

    def enter(self, out, i):
        cost = self.rows[i]["spread"] + 2 * self.c.slippage
        self.open = dict(order=out["order"], reports=out["reports"], at=i, cost=cost)

    def advance(self, i, final=False):
        """Feed closed bar i to the open bracket. Returns the fill when it closes."""
        held = self.open
        if not held:
            return None
        bar = Bar(**self.rows[i]["spot"])
        self.log("settlement_feed", bar.model_dump(mode="json"))
        if bar.time != clock(i) or bar.time.date() != clock(held["at"]).date():
            raise ValueError("invalid or cross-session settlement time")
        expired = i - held["at"] >= self.c.horizon
        if not (touch(held["order"], bar) or expired or final):
            return None
        last = "time exit" if expired else "replay end"
        fill = settle(held["order"], bar, held["cost"], last)
        fill.update(bars=i - held["at"], at=held["at"])
        self.log("settlement", fill)
        self.fills.append(fill)
        self.open = None
        equity = round(self.account.equity + fill["pnl"], 2)
        self.account = Account(
            equity=equity,
            peak=max(self.account.peak, equity),
            day_open=self.account.day_open,
        )
        self.drawdown = max(self.drawdown, 1 - equity / self.account.peak)
        self.reflect(held, bar, fill)
        return fill

    def reflect(self, held, bar, fill):
        truth = direction(bar.close - held["order"]["entry"], 0.15)
        misses = []
        for name, r in held["reports"].items():
            if name == "macro_redlines":
                continue
            hits, n = self.history.get(name, (0, 0))
            self.history[name] = (hits + int(r.vote == truth), n + 1)
            if r.vote != truth:
                misses.append(name)
        self.log(
            "reflection",
            dict(
                actual=truth,
                missed=misses,
                history=self.history,
                weights={k: (h + 2) / (n + 4) for k, (h, n) in self.history.items()},
                net_profitable=fill["pnl"] > 0,
            ),
        )


def replay(c, log, steps=1, stdio=False, approve=None, rows=None, provider=mock):
    rows = rows or tape()
    if steps < 1 or c.index + steps >= len(rows):
        raise ValueError("missing settlement bar")
    desk = Desk(c, log, rows)
    blocks: Counter[str] = Counter()
    outs = {}
    for i in range(c.index, c.index + steps):
        desk.advance(i)
        cfg = c.model_copy(update={"index": i})
        out = run(
            cfg,
            log,
            order,
            desk.view(),
            desk.history.copy(),
            provider=provider,
            stdio=stdio,
            approve=approve,
        )
        outs[i] = out
        if out["order"]:
            desk.enter(out, i)
        else:
            blocks[str(out["gates"][-1]["gate"])] += 1
    for j in range(i + 1, len(rows)):
        if not desk.open:
            break
        desk.advance(j, final=j == len(rows) - 1)
    for fill in desk.fills:
        outs[fill["at"]]["fill"] = fill
    pnl = [f["pnl"] for f in desk.fills]
    stats = dict(
        bars=steps,
        trades=len(pnl),
        blocked=dict(blocks),
        net_usd=round(sum(pnl), 2),
        win_rate=sum(x > 0 for x in pnl) / len(pnl) if pnl else None,
        max_drawdown=desk.drawdown,
        equity=desk.account.equity,
    )
    log("performance", stats)
    return out, stats
