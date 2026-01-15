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
from sqlalchemy.exc import SQLAlchemyError

from gracias_utils.lib.db_utils import DatabaseConnector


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

_connector: DatabaseConnector | None = None


def get_connector() -> DatabaseConnector:
    global _connector
    if _connector is None:
        _connector = DatabaseConnector()
    return _connector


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


@mcp.tool
def db_list_tables():
    """List all table names in the configured database."""
    conn = get_connector()
    return conn.get_table_names()


@mcp.tool
def db_get_ddl(table_name: str, schema: str | None = None):
    """Get the CREATE TABLE DDL for a given table (optional schema)."""
    conn = get_connector()
    try:
        return conn.get_ddl(table_name, schema)
    except SQLAlchemyError as exc:
        return {"error": str(exc)}


@mcp.tool
def db_get_foreign_keys(table_name: str):
    """Get foreign key metadata for a table."""
    conn = get_connector()
    return conn.get_foreign_keys(table_name)


@mcp.tool
def db_get_indexes(table_name: str):
    """Get indexes for a table."""
    conn = get_connector()
    return conn.get_indexes(table_name)


@mcp.tool
def db_get_unique_constraints(table_name: str):
    """Get unique constraints for a table."""
    conn = get_connector()
    return conn.get_unique_constraints(table_name)


@mcp.tool
def db_get_check_constraints(table_name: str):
    """Get check constraints for a table."""
    conn = get_connector()
    return conn.get_check_constraints(table_name)


@mcp.tool
def db_get_table_comment(table_name: str):
    """Get table comment for a table."""
    conn = get_connector()
    return conn.get_table_comment(table_name)


@mcp.tool
def db_insert_record(table_name: str, record: dict):
    """Insert a record into a table."""
    conn = get_connector()
    try:
        conn.insert_record(table_name, record)
        return {"status": "success"}
    except SQLAlchemyError as exc:
        return {"error": str(exc)}


def main():
    mcp.run(transport="http", port=int(port))
