import json
import os
import time
from typing import Optional

import pymssql
from loguru import logger
from pytest import fixture


class MockMSSQLConnection:
    def __init__(self, cursor=None, exception: Optional[Exception] = None):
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


@fixture(scope="session")
def docker_compose_file():
    return "resources/docker-compose.yaml"


@fixture(scope="session")
def docker_setup(docker_setup):
    if "MS_SQL_SERVER" in os.environ:
        return False
    return docker_setup


@fixture(scope="session")
def sql_server_details(docker_services):

    def sql_server_is_responsive():
        try:
            connection = pymssql.connect(server, username, password, database)
        except pymssql.Error as e:
            logger.warning("exception reaching SQL Server: {}", str(e))
            return False

        connection.close()
        return True

    if "MS_SQL_SERVER" in os.environ:
        server, username, password, database = (
            os.environ.get("MS_SQL_SERVER"),
            os.environ.get("MS_SQL_SERVER_USERNAME"),
            os.environ.get("MS_SQL_SERVER_PASSWORD"),
            os.environ.get("MS_SQL_SERVER_DATABASE"),
        )
        for _ in range(900):
            if sql_server_is_responsive():
                return server, username, password, database
            time.sleep(0.1)

        logger.critical("failed to reach SQL Server in time -- giving up")
        return None

    else:
        server, username, password, database = (
            "localhost",
            "sa",
            "AapNootMies123!",
            "tempdb",
        )

        docker_services.wait_until_responsive(
            timeout=90.0, pause=0.1, check=sql_server_is_responsive
        )

        return server, username, password, database
