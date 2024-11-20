from collections import namedtuple
from typing import Literal, Any

import pymssql

from .manager import MSSqlServerManagerFactory


StoreStrategyType = Literal["insert", "update", "upsert"]
IndexedRecord = namedtuple("IndexedRecord", ["index", "record"])


def quote_if_string(value: Any) -> Any:
    if isinstance(value, str):
        return f"'{value}'"
    return value


class Storer:

    def __init__(
            self,
            server: str,
            username: str,
            password: str,
            database: str,
            table: str,
            strategy: StoreStrategyType = "insert",
            primary_key: list[str] = None,
    ):
        if strategy == "insert" and (primary_key is None or len(primary_key) == 0):
            raise ValueError("Primary key must be provided when strategy is update or upsert")

        self._manager_factory = MSSqlServerManagerFactory(
            server,
            username,
            password,
            database,
        )
        self._table = table
        self._strategy = strategy
        self._primary_key = primary_key

    def _insert(self, connection: pymssql.Connection, records: list[dict]) -> list[str]:
        results = []

        with connection.cursor() as cursor:
            for record in records:
                columns = record.keys()
                column_names = ", ".join(columns)

                value_placeholders = ", ".join(["%s"] * len(columns))

                q = (
                    f"INSERT INTO {self._table} ({column_names}) "
                    f"VALUES ({value_placeholders})"
                )
            try:
                cursor.execute(q, [record[column] for column in columns])
            except pymssql.Error as e:
                results.append(f"error {e.__class__.__name__}: {e.args}")
            except pymssql.Warning as e:
                results.append(f"warning {e.__class__.__name__}: {e.args}")
            else:
                results.append("inserted")

        return results

    def _check_missing_columns(self, record: dict) -> list[str]:
        return [
            col_name
            for col_name in self._primary_key
            if col_name not in record.keys()
        ]

    def _compile_assignments(self, record: dict[str, Any]) -> str:
        assignments = [
            f"{col_name} = {quote_if_string(value)}"
            for col_name, value in record.items()
            if col_name not in self._primary_key
        ]
        return ", ".join(assignments)

    def _compile_where(self, record: dict[str, Any]) -> str:
        where = [
            f"{col_name} = {quote_if_string(value)}"
            for col_name, value in record.items()
            if col_name in self._primary_key
        ]
        return " AND ".join(where)

    def _update(self, connection: pymssql.Connection, records: list[dict]) -> list[str]:
        result = []

        with connection.cursor() as cursor:
            for record in records:
                missing_columns = self._check_missing_columns(record)
                if len(missing_columns) > 0:
                    missing_columns_str = ", ".join(missing_columns)
                    result.append(f"missing primary key columns: {missing_columns_str}")
                    continue

                assignments = self._compile_assignments(record)
                where = self._compile_where(record)
                q = f"UPDATE {self._table} SET {assignments} WHERE {where}"

                try:
                    cursor.execute(q)
                except pymssql.Error as e:
                    result.append(f"error {e.__class__.__name__}: {e.args}")
                    continue
                except pymssql.Warning as e:
                    result.append(f"warning {e.__class__.__name__}: {e.args}")

                if cursor.rowcount > 1:
                    result.append(f"updated {cursor.rowcount} records")
                elif cursor.rowcount == 1:
                    result.append("updated")
                else:
                    result.append("missing")

        return result

    def _upsert(self, connection: pymssql.Connection, records: list[dict]) -> list[str]:
        update_results = self._update(connection, records)
        records_to_insert = [
            IndexedRecord(index=index, record=record)
            for index, record in enumerate(records)
            if update_results[index] == "missing"
        ]
        if not records_to_insert:
            return update_results

        insert_results = self._insert(
            connection,
            [indexed_record.record for indexed_record in records_to_insert]
        )
        for insert_index, insert_result in enumerate(insert_results):
            original_index = records_to_insert[insert_index].index
            update_results[original_index] = insert_result
        return update_results

    def store(self, records: list[dict]) -> list[str]:
        if len(records) == 0:
            return []

        with self._manager_factory.create_manager() as connection:
            match self._strategy:
                case "insert":
                    results = self._insert(connection, records)
                case "update":
                    results = self._update(connection, records)
                case "upsert":
                    results = self._upsert(connection, records)
                case _:
                    raise ValueError("Strategy must be insert, update or upsert")

            connection.commit()
            return results
