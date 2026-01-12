import logging
import os
from dotenv import load_dotenv
from fastmcp import FastMCP
from gracias_utils.service.uapi import (
    fetch_bilibili_hotboard,
    fetch_tieba_hotboard,
    fetch_weibo_hotboard,
)
import logging
from rich.logging import RichHandler


def setup_logging(level=logging.INFO):
    logging.basicConfig(
        level="INFO",
        format="%(message)s",
        datefmt="[%X]",
        handlers=[RichHandler(rich_tracebacks=True)],
    )


setup_logging()
load_dotenv()
mcp = FastMCP("My MCP Server")
port = os.getenv("PORT", 8000)


@mcp.tool
def get_bilibili_hotboard():
    """Get hot news from bilibili."""
    res = fetch_bilibili_hotboard()
    return res


@mcp.tool
def get_weibo_hotboard():
    """Get hot news from weibo."""
    res = fetch_weibo_hotboard()
    return res


@mcp.tool
def get_tieba_hotboard():
    """Get hot news from tieba."""
    res = fetch_tieba_hotboard()
    return res


def main():
    mcp.run(transport="http", port=int(port))
