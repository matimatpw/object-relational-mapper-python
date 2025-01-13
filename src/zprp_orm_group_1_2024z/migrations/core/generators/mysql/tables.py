from zprp_orm_group_1_2024z.managers.i_base_manager import BaseManagerInterface
from zprp_orm_group_1_2024z.session.session import Session
from zprp_orm_group_1_2024z.migrations.core.generators.interfaces import BaseTableTranslator

from zprp_orm_group_1_2024z.migrations.core.generators.mysql.constraints import MySQLConstraintsTranslator

from zprp_orm_group_1_2024z.migrations.core.operations.table_operations import (
    CreateTableOperation,
    DropTableOperation,
)
from typing import Type, get_origin

class MySQLTableTranslator(BaseTableTranslator):

    translation_map = {
        CreateTableOperation: lambda operation: MySQLTableTranslator.translate_create_table_operation(operation),
        DropTableOperation: lambda operation: MySQLTableTranslator.translate_drop_table_operation(operation),
    }

    @staticmethod
    def translate_create_table_operation(operation: CreateTableOperation) -> str:
        columns_definitions = []
        primary_keys = []
        foreign_keys = []

        for field_name, field_info in operation.fields.items():
            col_def = f"`{field_name}` {get_mysql_sql_type(field_info.annotation)}"

            if not field_info.nullable:
                col_def += " NOT NULL"

            if field_info.unique:
                col_def += " UNIQUE"

            if field_info.default is not None:
                col_def += f" DEFAULT '{field_info.default}'" if isinstance(field_info.default, str) else f" DEFAULT {field_info.default}"

            if field_info.primary_key:
                primary_keys.append(f"`{field_name}`")

            columns_definitions.append(col_def)

            if field_info.foreign_key:
                foreign_key_constraint = MySQLConstraintsTranslator.translate_foreign_key_constraint(field_info.foreign_key, field_info.ondelete)
                foreign_keys.append(foreign_key_constraint)

        if primary_keys:
            columns_definitions.append(f"PRIMARY KEY ({', '.join(primary_keys)})")

        full_table_definition = ", ".join(columns_definitions + foreign_keys)

        raw_sql = f"CREATE TABLE IF NOT EXISTS `{operation.table_name}` ({full_table_definition}) ENGINE=InnoDB;"

        print(f"SQL -> {raw_sql}")

        return raw_sql

    @staticmethod
    def translate_drop_table_operation(operation: DropTableOperation) -> str:
        raw_sql = f"DROP TABLE `{operation.table_name}`;"
        print(f"SQL -> {raw_sql}")
        return raw_sql


def get_mysql_sql_type(python_type: Type) -> str:
    """Converts a Python type to an SQL type."""
    mapping = {
        int: "INT",
        str: "VARCHAR(255)",
        float: "REAL",
        bool: "BOOLEAN",
        dict: "TEXT",
    }
    if get_origin(python_type):
        return mapping.get(python_type.__args__[0], "TEXT")
    return mapping.get(python_type, "VARCHAR(255)")

