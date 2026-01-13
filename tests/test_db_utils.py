from dotenv import load_dotenv
import pytest
from sqlalchemy import (
    Column,
    ForeignKey,
    Integer,
    MetaData,
    String,
    Table,
    inspect,
    text,
)

from gracias_utils.lib.db_utils import DatabaseConnector

load_dotenv()


@pytest.fixture(scope="module")
def connector():
    conn = DatabaseConnector()
    metadata = MetaData()
    metadata.drop_all(bind=conn.engine)
    if conn.engine.dialect.name == "sqlite":
        with conn.engine.connect() as raw:
            raw.execute(text("PRAGMA foreign_keys=ON"))
    yield conn
    metadata.reflect(bind=conn.engine)
    metadata.drop_all(bind=conn.engine)


@pytest.fixture(scope="module")
def setup_tables(connector):
    metadata = MetaData()

    authors = Table(
        "authors",
        metadata,
        Column("id", Integer, primary_key=True),
        Column("name", String(100), nullable=False),
    )

    books = Table(
        "books",
        metadata,
        Column("id", Integer, primary_key=True),
        Column("title", String(200), nullable=False),
        Column("author_id", Integer, ForeignKey("authors.id"), nullable=False),
    )

    metadata.create_all(bind=connector.engine)
    connector.inspector = inspect(connector.engine)
    yield {"metadata": metadata, "tables": {"authors": authors, "books": books}}
    metadata.drop_all(bind=connector.engine)


def test_get_table_names(connector, setup_tables):
    tables = connector.get_table_names()
    assert "authors" in tables
    assert "books" in tables


def test_get_ddl(connector, setup_tables):
    ddl = connector.get_ddl("books")
    ddl_lower = ddl.lower()
    assert "create table" in ddl_lower
    assert "books" in ddl_lower
    assert "author_id" in ddl_lower


def test_get_foreign_keys(connector, setup_tables):
    fks = connector.get_foreign_keys("books")
    assert len(fks) == 1
    fk = fks[0]
    assert fk["referred_table"] == "authors"
    assert fk["constrained_columns"] == ["author_id"]
    assert fk["referred_columns"] == ["id"]


def test_insert_record(connector, setup_tables):
    connector.insert_record("authors", {"id": 1, "name": "Alice"})
    with connector.engine.connect() as conn:
        row = conn.execute(
            text("SELECT name FROM authors WHERE id=:id"), {"id": 1}
        ).fetchone()
    assert row is not None
    assert row[0] == "Alice"
