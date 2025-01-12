from zprp_orm_group_1_2024z.managers.i_base_manager import BaseManagerInterface
from zprp_orm_group_1_2024z.session.session import Session
from zprp_orm_group_1_2024z.migrations.core.generators.interfaces import BaseTableTranslator

from zprp_orm_group_1_2024z.migrations.core.operations.table_operations import (
    CreateTableOperation,
    DropTableOperation,
)
from typing import Type, get_origin

class PostgreSQLTableTranslator(BaseTableTranslator):

    translation_map = {
        CreateTableOperation: lambda operation: PostgreSQLTableTranslator.translate_create_table_operation(operation),
        DropTableOperation: lambda operation: PostgreSQLTableTranslator.translate_drop_table_operation(operation),
    }

    @staticmethod
    def translate_create_table_operation(operation: CreateTableOperation) -> str:
        # first_field_name, first_field_info = next(iter(operation.fields.items()))
        # print(first_field_info.annotation)
        columns_definitions = ", ".join(
            f"{field_name} {get_postgres_sql_type(field_info.annotation)}" +
            (f" DEFAULT {field_info.default}" if field_info.default is not None else "")
            for field_name, field_info in operation.fields.items()
        )
        raw_sql = f"CREATE TABLE {operation.table_name} ({columns_definitions});"
        print(f"SQL -> {raw_sql}")
        return raw_sql

    @staticmethod
    def translate_drop_table_operation(operation: DropTableOperation) -> str:
        raw_sql = f"DROP TABLE {operation.table_name};"
        print(f"SQL -> {raw_sql}")
        return raw_sql


def get_postgres_sql_type(python_type: Type) -> str:
    """Converts a Python type to an SQL type."""
    mapping = {
        int: "INTEGER",
        str: "TEXT",
        float: "REAL",
        bool: "BOOLEAN",
        dict: "JSON",
    }
    if get_origin(python_type):
        return mapping.get(python_type.__args__[0], "TEXT")
    return mapping.get(python_type, "TEXT")
