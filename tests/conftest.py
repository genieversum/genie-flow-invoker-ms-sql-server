import json
from typing import Optional


class MockMSSQLConnection:
    def __init__(self, cursor = None, exception: Optional[Exception] = None):
        self._cursor = cursor
        self._exception = exception
        self.open = exception is None

    def cursor(self, *args, **kwargs):
        if self._exception is not None:
            raise self._exception

        return self._cursor

    def close(self):
        self.open = False

    def commit(self):
        pass


class MockMSSQLCursor:
    def __init__(
            self,
            results: dict[str, list] | dict[tuple[str, str], str] = None,
            missing: dict[str, list] = None,
            exception: Optional[Exception] = None,
    ):
        self._results = results
        self._missing = missing
        self._exception = exception
        self.rowcount = 0
        self.result = []

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        pass

    def execute(self, sql: str, *args):
        if self._exception is not None:
            raise self._exception

        if self._results and sql in self._results:
            results = self._results[sql]
            self.result.extend(results)
            self.rowcount = len(results)
            return

        composite_key = (sql, json.dumps(args))
        if self._results and composite_key in self._results:
            results = self._results[composite_key]
            self.result.append(results)
            self.rowcount = len(results)
            return

        if self._missing and sql in self._missing:
            results = self._missing[sql]
            self.result.extend(results)

        self.rowcount = 0

    def fetchone(self):
        return self.result[0]

    def fetchall(self):
        return self.result
