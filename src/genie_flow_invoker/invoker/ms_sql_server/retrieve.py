from dataclasses import Field
from typing import Optional

from pydantic import BaseModel
import pymssql

from .core import MSSqlServerManager, MSSqlServerManagerFactory


class RetrievedResults(BaseModel):
    results: list[dict] = Field(default_factory=list)
    error: Optional[str] = Field(None)

class Retriever:

    def __init__(
            self,
            server: str,
            username: str,
            password: str,
            database: str,
            table: str,
            top: Optional[int] = None,
            sort_order: Optional[list[str]] = None,
    ):
        self._manager_factory = MSSqlServerManagerFactory(
            server,
            username,
            password,
            database,
        )
        self._table = table
        self._top = top
        self._sort_order = sort_order

    def _compile_query(self) -> str:
        top = f" TOP {self._top}" if self._top is not None else ""

        if self._sort_order is not None and len(self._sort_order) > 0:
            order = [
                f"{sort_col[1:]} DESC" if sort_col.startswith("-") else sort_col
                for sort_col in self._sort_order
            ]
            sort_order = " ORDER BY " + ", ".join(order)

        return f"SELECT{top} * FROM {self._table}{sort_order};"

    def retrieve(self) -> RetrievedResults:
        with self._manager_factory.create_manager() as connection:
            with connection.cursor(as_dict=True) as cursor:
                try:
                    cursor.execute(self._compile_query())
                except pymssql.Error as e:
                    return RetrievedResults(
                        error=f"error {e.__class__.__name__}: {e.args}",
                    )
                except pymssql.Warning as e:
                    return RetrievedResults(
                        error=f"warning {e.__class__.__name__}: {e.args}",
                    )
                else:
                    return RetrievedResults(
                        results=cursor.fetchall(),
                    )
