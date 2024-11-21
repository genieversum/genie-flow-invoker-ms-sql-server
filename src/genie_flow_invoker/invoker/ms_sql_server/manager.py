from typing import Optional

from loguru import logger
import pymssql


class MSSQLServerManager:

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
        if self._connection is not None:
            logger.critical("Entering a context manager that is already entered")
            raise RuntimeError("Entering a context manager that is already entered")

        logger.info(
            "Creating connection to server {} with username {}",
            self._server,
            self._username
        )
        try:
            self._connection = pymssql.connect(
                self._server,
                self._username,
                self._password,
                self._database,
            )
        except Exception as e:
            logger.exception(e)
            raise

        return self._connection

    def __exit__(self, exc_type, exc_val, exc_tb):
        logger.info(
            "Closing connection to server {} with username {}",
            self._server,
            self._username,
        )
        try:
            self._connection.close()
        except Exception as e:
            logger.exception(e)
            raise


class MSSQLServerManagerFactory:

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
        return MSSQLServerManager(
            self._server,
            self._username,
            self._password,
            self._database,
        )


class MSSQLServerOperator:

    def __init__(
            self,
            server: str,
            username: str,
            password: str,
            database: str,
    ):
        self._manager_factory = MSSQLServerManagerFactory(
            server,
            username,
            password,
            database,
        )
