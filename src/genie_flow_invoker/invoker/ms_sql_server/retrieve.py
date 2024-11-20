from typing import Optional

import pymssql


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
        self.conn = pymssql.connect(server, username, password, database)
        self._table = table
        self._top = top
        self._sort_order = sort_order

    def _compile_query(self) -> str:
        top = f"TOP {self._top}" if self._top is not None else ""

        if self._sort_order is not None and len(self._sort_order) > 0:
            order = [
                f"{sort_col[1:]} DESC" if sort_col.startswith("-") else sort_col
                for sort_col in self._sort_order
            ]
            sort_order = "ORDER BY " + ", ".join(order)

        return f"SELECT {top} * FROM {self._table} {sort_order};"

    def retrieve(self) -> list[dict]:
        with self.conn.cursor(as_dict=True) as cursor:
            cursor.execute(self._compile_query())
            results = cursor.fetchall()

        return results
