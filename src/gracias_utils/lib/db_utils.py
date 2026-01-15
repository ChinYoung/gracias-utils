# db_utils.py
import logging
import os

from dotenv import load_dotenv
from sqlalchemy import create_engine, inspect, text, MetaData, Table
from sqlalchemy.schema import CreateTable
from typing import List


class DatabaseConnector:
    def __init__(self):
        load_dotenv()
        db_url = os.getenv("DB_URL")
        if db_url is None or db_url.strip() == "":
            driver = os.getenv("DB_DRIVER", "postgresql+psycopg2")
            user = os.getenv("DB_USER")
            password = os.getenv("DB_PASSWORD")
            host = os.getenv("DB_HOST", "localhost")
            port = os.getenv("DB_PORT", "5432")
            name = os.getenv("DB_NAME")
            if not all([user, password, name]):
                raise ValueError(
                    "Provide DB_URL or set DB_USER, DB_PASSWORD, and DB_NAME in the environment"
                )
            db_url = f"{driver}://{user}:{password}@{host}:{port}/{name}"

        logging.info("Connecting to database at %s", db_url)
        self.engine = create_engine(db_url)
        self.inspector = inspect(self.engine)

    def get_table_names(self) -> List[str]:
        res = self.inspector.get_table_names()
        logging.info("Found tables: %s", res)
        return res

    def get_ddl(self, table_name: str, schema: str | None = None) -> str:
        metadata = MetaData()
        table = Table(table_name, metadata, schema=schema, autoload_with=self.engine)
        return str(CreateTable(table).compile(self.engine))

    def get_foreign_keys(self, table_name: str):
        return self.inspector.get_foreign_keys(table_name)

    def get_indexes(self, table_name: str):
        return self.inspector.get_indexes(table_name)

    def get_unique_constraints(self, table_name: str):
        return self.inspector.get_unique_constraints(table_name)

    def get_check_constraints(self, table_name: str):
        return self.inspector.get_check_constraints(table_name)

    def get_table_comment(self, table_name: str):
        return self.inspector.get_table_comment(table_name)

    def insert_record(self, table_name: str, record: dict):
        """参数化插入"""
        columns = list(record.keys())
        placeholders = ", ".join([f":{col}" for col in columns])
        query = text(
            f"INSERT INTO {table_name} ({', '.join(columns)}) VALUES ({placeholders})"
        )
        with self.engine.connect() as conn:
            conn.execute(query, record)
            conn.commit()
