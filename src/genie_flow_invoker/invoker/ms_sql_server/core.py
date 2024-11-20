from typing import Optional

import pymssql


class MSSqlServerManager:

    def __init__(
            self,
            server: str,
            username: str,
            password: str,
            database: str,
    ):
        self._server = server
        self._username = username
        self._password = password
        self._database = database
        self._connection: Optional[pymssql.Connection] = None

    def __enter__(self):
        self._connection = pymssql.connect(
            self._server,
            self._username,
            self._password,
            self._database,
        )
        return self._connection

    def __exit__(self, exc_type, exc_val, exc_tb):
        self._connection.close()


class MSSqlServerManagerFactory:

    def __init__(
            self,
            server: str,
            username: str,
            password: str,
            database: str,
    ):
        self._server = server
        self._username = username
        self._password = password
        self._database = database

    def create_manager(self):
        return MSSqlServerManager(
            self._server,
            self._username,
            self._password,
            self._database,
        )
