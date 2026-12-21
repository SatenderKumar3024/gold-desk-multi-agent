"""Register the four providers on a single offline MCP stdio endpoint."""

from mcp.server.fastmcp import FastMCP
from .calendar.mock import get_calendar
from .market_data.mock import get_prices, get_etf_flows
from .news.mock import get_news
from .macro_series.mock import get_macro_series

TOOLS = {
    f.__name__: f
    for f in (get_prices, get_news, get_calendar, get_macro_series, get_etf_flows)
}
if __name__ == "__main__":
    server = FastMCP("Gold Desk")
    for f in TOOLS.values():
        server.add_tool(f)
    server.run(transport="stdio")
