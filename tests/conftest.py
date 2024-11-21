from typing import Optional


class MockMSSQLConnection:
    def __init__(self, cursor):
        self._cursor = cursor

    def cursor(self):
        return self._cursor


class MockMSSQLCursor:
    def __init__(self, results: list[dict], exception: Optional[Exception] = None):
        self._results = results
        self._exception = exception

    def execute(self, sql, *args):
        if self._exception is not None:
            raise self._exception

    def fetchone(self):
        return self._results[0]

    def fetchall(self):
        return self._results
