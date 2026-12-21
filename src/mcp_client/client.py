"""Call MCP over stdio or in process. Never substitute data after a failure."""

import sys
import asyncio
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from mcp_servers.server import TOOLS
from src.gates.data import check
from src.schemas.models import Prices, News, Calendar, Macro, ETF, Snapshot, Feed

SCHEMAS: dict[str, type[Feed]] = dict(
    prices=Prices, news=News, calendar=Calendar, macro_series=Macro, etf_flows=ETF
)


async def pull(index, clock, age, audit, session=None):
    result = {}
    for field, schema in SCHEMAS.items():
        name = "get_" + field
        audit.log("request", tool=name, index=index)
        try:
            if session:
                reply = await session.call_tool(name, {"index": index})
                if reply.isError:
                    raise ValueError("MCP tool error")
                raw = reply.structuredContent
            else:
                raw = TOOLS[name](index)
            audit.log("response", tool=name, payload=raw)
            feed = schema.model_validate(raw)
            check(feed, clock, age)
            if result and feed.asof != result["prices"].asof:
                raise ValueError("clocks disagree")
            result[{"macro_series": "macro", "etf_flows": "etf"}.get(field, field)] = (
                feed
            )
            audit.log(
                "quality",
                tool=name,
                age_seconds=(clock - feed.asof).total_seconds(),
                complete=True,
            )
        except Exception as exc:
            audit.log("outage", tool=name, error=str(exc))
            raise
    return Snapshot(asof=result["prices"].asof, **result)


async def fetch(index, clock, age, audit, stdio=False):
    if not stdio:
        return await pull(index, clock, age, audit)
    async with (
        asyncio.timeout(30),
        stdio_client(
            StdioServerParameters(
                command=sys.executable, args=["-m", "mcp_servers.server"]
            )
        ) as streams,
    ):
        async with ClientSession(*streams) as session:
            await session.initialize()
            return await pull(index, clock, age, audit, session)
