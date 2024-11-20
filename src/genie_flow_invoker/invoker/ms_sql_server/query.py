import pymssql

from .manager import MSSqlServerManagerFactory
from .model import RetrievedResults


class Querier:

    def __init__(
            self,
            server: str,
            username: str,
            password: str,
            database: str,
    ):
        self._manager_factory = MSSqlServerManagerFactory(
            server,
            username,
            password,
            database,
        )

    def query(self, query: str) -> RetrievedResults:
        with self._manager_factory.create_manager() as connection:
            with connection.cursor() as cursor:
                try:
                    cursor.execute(query)
                except pymssql.Error as e:
                    return RetrievedResults(
                        error=f"error {e.__class__.__name__}: {e.args}",
                    )
                except pymssql.Warning as e:
                    return RetrievedResults(
                        results=cursor.fetchall() if cursor.rowcount > 0 else [],
                        error=f"warning {e.__class__.__name__}: {e.args}",
                    )
                else:
                    return RetrievedResults(
                        results=cursor.fetchall() if cursor.rowcount > 0 else [],
                    )
