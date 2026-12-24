"""Local registry shared by mock calls and a standards-based FastMCP stdio process."""

from .market_data import get_prices, get_etf_flows, window
from .macro_series import get_macro_series
from .news import get_news
from .calendar import get_calendar

TOOLS = {
    f.__name__: f
    for f in (get_prices, get_news, get_calendar, get_macro_series, get_etf_flows)
}


def mock(name, index):
    return dict(
        tool=name,
        time=window(index)[-1]["spot"]["time"],
        healthy=True,
        data=TOOLS[name](index),
    )


def bind(name):
    def fetch(index: int) -> dict[str, object]:
        return mock(name, index)

    return fetch


if __name__ == "__main__":
    from mcp.server.fastmcp import FastMCP

    server = FastMCP("Gold Desk")
    for key, func in TOOLS.items():
        server.add_tool(
            bind(key),
            name=key,
            description="Synthetic " + key + " at a closed bar index",
        )
    server.run(transport="stdio")
