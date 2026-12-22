"""Validate and audit each tool envelope. Never silently switch providers after errors."""

import sys
import json
import asyncio
from datetime import datetime, UTC, timedelta
from pydantic import AwareDatetime, StrictBool
from src.schemas import Snapshot, Model
from src.gates.data import check
from mcp_servers.server import mock, TOOLS


class Envelope(Model):
    tool: str
    time: AwareDatetime
    healthy: StrictBool
    data: object


def clock(i):
    return datetime(2026, 1, 7, 10, tzinfo=UTC) + timedelta(minutes=5 * i)


async def pull(c, log, provider=mock, stdio=False):
    async def collect(session=None):
        values = {}
        for name, field in zip(
            TOOLS, ("prices", "news", "calendar", "macro", "gld_tonnes"), strict=True
        ):
            log("request", dict(tool=name, index=c.index))
            if session:
                result = await session.call_tool(name, {"index": c.index})
                if result.isError:
                    raise ValueError(name + " unavailable")
                raw = result.structuredContent
            else:
                raw = provider(name, c.index)
            log("response", raw)
            env = Envelope.model_validate(raw)
            if env.tool != name or not env.healthy or env.time != clock(c.index):
                raise ValueError(name + " unhealthy or timestamp mismatch")
            values[field] = env.data
        snap = Snapshot.model_validate_json(
            json.dumps(
                dict(asof=clock(c.index).isoformat(), **values), allow_nan=False
            ),
            strict=True,
        )
        check(snap, clock(c.index), c)
        return snap

    if not stdio:
        return await collect()
    from mcp import ClientSession, StdioServerParameters
    from mcp.client.stdio import stdio_client

    async with (
        asyncio.timeout(25),
        stdio_client(
            StdioServerParameters(
                command=sys.executable, args=["-m", "mcp_servers.server"]
            )
        ) as streams,
        ClientSession(*streams) as session,
    ):
        await session.initialize()
        return await collect(session)
