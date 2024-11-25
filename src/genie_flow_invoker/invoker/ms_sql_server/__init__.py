import json
from abc import ABC
from typing import Optional

from genie_flow_invoker.genie import GenieInvoker
from genie_flow_invoker.invoker.ms_sql_server.query import Querier
from genie_flow_invoker.invoker.ms_sql_server.retrieve import Retriever
from genie_flow_invoker.invoker.ms_sql_server.store import StoreStrategyType, Storer
from genie_flow_invoker.utils import get_config_value


class AbstractMSSQLServerInvoker(GenieInvoker, ABC):

    def __init__(
            self,
            server: str,
            username: str,
            password: str,
            database: str,
    ):
        self.base_config = dict(
            server=server,
            username=username,
            password=password,
            database=database,
        )

    @classmethod
    def _get_operator_config(cls, config: dict) -> dict:
        return dict(
            server=get_config_value(
                config,
                "MS_SQL_SERVER",
                "server",
                "SQL Server hostname",
            ),
            username=get_config_value(
                config,
                "MS_SQL_SERVER_USERNAME",
                "username",
                "SQL Server username",
            ),
            password=get_config_value(
                config,
                "MS_SQL_SERVER_PASSWORD",
                "password",
                "SQL Server password",
            ),
            database = get_config_value(
                config,
                "MS_SQL_SERVER_DATABASE",
                "database",
                "SQL Server database name",
            ),
        )

    def compile_config(self, content: str) -> dict:
        try:
            override_config = json.loads(content)
        except json.decoder.JSONDecodeError:
            override_config = {}

        config = self.base_config.copy()
        config.update(override_config)
        return config


class AbstractMSSQLServerWithTableInvoker(AbstractMSSQLServerInvoker, ABC):

    def __init__(
            self,
            server: str,
            username: str,
            password: str,
            database: str,
            table: str,
    ):
        super().__init__(server, username, password, database)
        self.base_config["table"] = table

    @classmethod
    def _get_operator_config(cls, config: dict) -> dict:
        result = super()._get_operator_config(config)
        result["table"] = get_config_value(
            config,
            "MS_SQL_SERVER_TABLE",
            "table",
            "SQL Server table name",
        )
        return result


class MSSQLServerRetrieveInvoker(AbstractMSSQLServerWithTableInvoker):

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
        super().__init__(server, username, password, database, table)
        self.base_config["top"] = top
        self.base_config["sort_order"] = sort_order


    @classmethod
    def from_config(cls, config: dict):
        operator_config = cls._get_operator_config(config)
        operator_config["top"]=config.get("top", None)
        operator_config["sort_order"]=config.get("sort_order", None)
        return cls(**operator_config)

    def invoke(self, content: str) -> str:
        config = self.compile_config(content)
        retriever = Retriever(**config)
        result = retriever.retrieve()

        return result.model_dump_json()


class MSSQLServerStoreInvoker(AbstractMSSQLServerWithTableInvoker):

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
        super().__init__(server, username, password, database, table)
        self.base_config["strategy"] = strategy
        self.base_config["primary_key"] = primary_key

    @classmethod
    def from_config(cls, config: dict):
        operator_config = super()._get_operator_config(config)
        operator_config["strategy"] = config.get("strategy", None)
        operator_config["primary_key"] = config.get("primary_key", None)
        return cls(**operator_config)

    def invoke(self, content: str) -> str:
        try:
            records = json.loads(content)
        except json.decoder.JSONDecodeError:
            records = []

        if not isinstance(records, list):
            records = [records]
        storer = Storer(**self.base_config)
        result = storer.store(records)

        return json.dumps(result)


class MSSWLServerQueryInvoker(AbstractMSSQLServerInvoker):

    @classmethod
    def from_config(cls, config: dict):
        config = cls._get_operator_config(config)
        return cls(**config)

    def invoke(self, content: str) -> str:
        querier = Querier(**self.base_config)
        result = querier.query(content)
        return result.model_dump_json()
