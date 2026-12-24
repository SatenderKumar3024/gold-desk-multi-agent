"""Run python -m tour.build at the repository root after engine changes."""
import asyncio
import inspect
import json
from datetime import datetime, timedelta
from pathlib import Path
from unittest.mock import patch

from src.agents import portfolio_manager as pm
from src.data.replay import config
from src.gates.data import check
from src.mcp_client.client import fetch, pull, TOOLS
from src.observability.audit import Audit, verify
from src.schemas.models import Account


async def record(delay=0, spread=0.2):
    cfg = config("settings")
    clock = datetime.fromisoformat(cfg["asof"]) + timedelta(seconds=delay)
    audit = Audit()
    prices = TOOLS["get_prices"]
    try:
        with patch.dict(TOOLS, {"get_prices": lambda i: dict(prices(i), spread=spread)}):
            s = await fetch(39, clock, cfg["max_age_seconds"], audit)
        reports = pm.analyze(s)
        memo = pm.propose(reports, Account(), spread)
        audit.log("proposal", memo=memo.model_dump())
        result = dict(reports=reports.model_dump(mode="json"), memo=memo.model_dump())
    except ValueError as exc:
        if not delay or str(exc) != "stale or future feed":
            raise
        result = dict(error=str(exc))
    finally:
        audit.close()
    assert verify(audit.path) == audit.head
    rows = [json.loads(line) for line in audit.path.read_text().splitlines()]
    bars = rows[1]["data"]["payload"]["spot"]
    return dict(**result, delay=delay, spread=spread, closes=[b["close"] for b in bars],
                time=bars[-1]["time"], log=[r["event"] + " " + r["data"].get("tool","")
                                          for r in rows])


async def build():
    runs = [await record(), await record(spread=2), await record(delay=301)]
    assert [r.get("memo", {}).get("side") for r in runs] == ["BUY", "HOLD", None]
    sources = []
    for fn in (pull, check, pm.news_agent, pm.red_agent, pm.quant_agent,
               pm.probability_agent, pm.price_agent, pm.propose):
        path = Path(inspect.getfile(fn)).relative_to(Path.cwd())
        sources.append([str(path), inspect.getsourcelines(fn)[1], inspect.getsource(fn)])
    template = Path("tour/template.html").read_text()
    data = json.dumps([runs, sources], allow_nan=False).replace("<", r"\u003c")
    Path("docs/index.html").write_text(template.replace("/*DATA*/", data))


if __name__ == "__main__":
    asyncio.run(build())
