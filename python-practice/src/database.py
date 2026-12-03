import os

import psycopg
from psycopg.rows import dict_row


class Database:
    def connect(self) -> psycopg.Connection:
        return psycopg.connect(
            host=os.environ["DB_HOST"],
            port=int(os.environ["DB_PORT"]),
            dbname=os.environ["DB_NAME"],
            user=os.environ["DB_USER"],
            password=os.environ["DB_PASSWORD"],
        )


class BaseRepository:
    def __init__(self, connection: psycopg.Connection):
        self._connection = connection

    def _fetch_all(self, query: str) -> list[dict]:
        with self._connection.cursor(row_factory=dict_row) as cursor:
            cursor.execute(query)
            return cursor.fetchall()

    def _execute_many(self, query: str, rows: list[tuple]) -> None:
        with self._connection.cursor() as cursor:
            cursor.executemany(query, rows)
