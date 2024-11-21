import json

import pymssql

from conftest import MockMSSQLCursor, MockMSSQLConnection
from genie_flow_invoker.invoker.ms_sql_server.store import Storer


def test_store_table_not_found(monkeypatch):

    def connect(*args, **kwargs):
        cursor = MockMSSQLCursor(
            exception=pymssql.OperationalError("Table not found"),
        )
        return MockMSSQLConnection(cursor)

    monkeypatch.setattr(pymssql, "connect", connect)

    storer = Storer(
        "localhost",
        "some-user",
        "some-pass",
        "some-database",
        "tesy",
        "insert",
    )
    result = storer.store([dict(aap=1)])

    assert result == ["error OperationalError: ('Table not found',)"]


def test_store_insert(monkeypatch):
    cursor = MockMSSQLCursor(
        results={
            (
                "INSERT INTO tesy (aap, noot) VALUES (%s, %s);",
                json.dumps([(i, 10 * i)]),
            ): dict(aap=i, noot=10 * i)
            for i in range(1, 3)
        }
    )

    def connect(*args, **kwargs):
        return MockMSSQLConnection(cursor)

    monkeypatch.setattr(pymssql, "connect", connect)

    storer = Storer(
        "localhost",
        "some-user",
        "some-pass",
        "some-database",
        "tesy",
        "insert",
    )
    result = storer.store([dict(aap=1, noot=10), dict(aap=2, noot=20)])

    assert result == ["inserted", "inserted"]
    assert cursor.result == [dict(aap=1, noot=10), dict(aap=2, noot=20)]
