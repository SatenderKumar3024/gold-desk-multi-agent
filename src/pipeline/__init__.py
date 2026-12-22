"""Fail-closed state machine, with an append-only record of each transition."""

from typing import Any
import asyncio
import sys
from src.agents import team
from src.agents.manager import synthesize
from src.mcp_client import pull, clock, mock
from src.gates import data, reports, consensus, math, risk, execution
from src.schemas import Account


def run(
    c,
    log,
    broker,
    account=Account(),
    history=None,
    provider=mock,
    stdio=False,
    approve=None,
):
    history = history or {}
    out: dict[str, Any] = {
        "gates": [],
        "decision": "HOLD",
        "order": None,
        "memo": None,
        "reports": {},
    }

    def gate(i, passed, reason):
        record = dict(gate=i, passed=passed, reason=reason)
        log("gate", record)
        out["gates"].append(record)

    log(
        "start",
        dict(
            config=c.model_dump(),
            account=account.model_dump(),
            weights=history,
            clock=clock(c.index).isoformat(),
        ),
    )
    i = 0
    try:
        s = asyncio.run(pull(c, log, provider, stdio))
        log("snapshot", s.model_dump(mode="json"))
        gate(i, True, data.check(s, clock(c.index), c))
        i = 1
        r = team(s, c)
        out["reports"] = r
        for report in r.values():
            log("report", report.model_dump(mode="json"))
        gate(i, True, reports.check(r, c))
        i = 2
        m = synthesize(r, c, account, history, s.prices.spread)
        out["memo"] = m
        log("memo", m.model_dump())
        gate(i, True, consensus.check(m, r, c, history))
        i = 3
        gate(i, True, math.check(m, s, account, c, log))
        i = 4
        gate(i, True, risk.check(m, s, account, c))
        i = 5
        ok = bool((c.live_enabled or c.require_approval) and approve and approve(m))
        log("human_approval", ok)
        order = execution.check(m, c, ok, broker)
        if not order:
            raise ValueError("paper order rejected")
        log("paper_order", order)
        gate(i, True, "paper order accepted")
        out.update(decision=m.action, order=order)
    except Exception as exc:
        reason = f"{type(exc).__name__} {exc}"
        gate(i, False, reason)
        log("alert", reason)
        print(f"ALERT G{i} {reason}", file=sys.stderr)
    log("decision", out["decision"])
    return out
