"""Walk forward one closed bar at a time. Learn only after order settlement."""

from collections import Counter
from mcp_servers.market_data import tape
from src.execution.paper import order, settle
from src.pipeline import run
from src.mcp_client import clock
from src.schemas import Bar, Account
from src.agents.base_agent import direction


def replay(c, log, steps=1, stdio=False, approve=None):
    a = Account()
    history: dict[str, tuple[int, int]] = {}
    trades = []
    blocks: Counter[str] = Counter()
    dd = 0.0
    if steps < 1 or c.index + steps >= len(tape()):
        raise ValueError("missing settlement bar")
    for i in range(c.index, c.index + steps):
        cfg = c.model_copy(update={"index": i})
        out = run(cfg, log, order, a, history.copy(), stdio=stdio, approve=approve)
        if not out["order"]:
            blocks[str(out["gates"][-1]["gate"])] += 1
            continue
        bar = Bar(**tape()[i + 1]["spot"])
        cost = tape()[i]["spread"] + 2 * c.slippage
        log("settlement_feed", bar.model_dump(mode="json"))
        if bar.time != clock(i + 1) or bar.time.date() != clock(i).date():
            raise ValueError("invalid or cross-session settlement time")
        fill = settle(out["order"], bar, cost)
        log("settlement", fill)
        out["fill"] = fill
        trades.append(fill["pnl"])
        equity = round(a.equity + fill["pnl"], 2)
        a = Account(equity=equity, peak=max(a.peak, equity), day_open=a.day_open)
        dd = max(dd, 1 - equity / a.peak)
        truth = direction(bar.close - out["order"]["entry"], 0.15)
        misses = []
        for name, r in out["reports"].items():
            if name == "macro_redlines":
                continue
            hits, n = history.get(name, (0, 0))
            history[name] = (hits + int(r.vote == truth), n + 1)
            if r.vote != truth:
                misses.append(name)
        log(
            "reflection",
            dict(
                actual=truth,
                missed=misses,
                history=history,
                weights={k: (h + 2) / (n + 4) for k, (h, n) in history.items()},
                net_profitable=fill["pnl"] > 0,
            ),
        )
    stats = dict(
        bars=steps,
        trades=len(trades),
        blocked=dict(blocks),
        net_usd=round(sum(trades), 2),
        win_rate=sum(t > 0 for t in trades) / len(trades) if trades else None,
        max_drawdown=dd,
        equity=a.equity,
    )
    log("performance", stats)
    return out, stats
