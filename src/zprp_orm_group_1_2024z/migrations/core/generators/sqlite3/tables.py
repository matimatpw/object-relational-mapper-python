from zprp_orm_group_1_2024z.managers.sqlite.sqlite_utils import SqliteUtils
from zprp_orm_group_1_2024z.migrations.core.generators.interfaces import (
    BaseTableTranslator,
)
from zprp_orm_group_1_2024z.migrations.core.operations.table_operations import (
    CreateTableOperation,
    DropTableOperation,
)

from zprp_orm_group_1_2024z.migrations.core.generators.sqlite3.constraints import (
    SQLiteConstraintsTranslator,
)
from typing import Type, get_origin


class SQLiteTableTranslator(BaseTableTranslator):

    translation_map = {
        CreateTableOperation: lambda operation: SQLiteTableTranslator.translate_create_table_operation(
            operation
        ),
        DropTableOperation: lambda operation: SQLiteTableTranslator.translate_drop_table_operation(
            operation
        ),
    }

    @staticmethod
    def translate_create_table_operation(operation: CreateTableOperation) -> str:
        columns_definitions = []
        primary_keys = []
        foreign_keys = []

        for field_name, field_info in operation.fields.items():
            col_def = f"{field_name} {SqliteUtils.get_sql_type(field_info.annotation)}"

            if not field_info.nullable:
                col_def += " NOT NULL"

            if field_info.unique:
                col_def += " UNIQUE"

            if field_info.default is not None:
                col_def += f" DEFAULT {field_info.default}"

            if field_info.primary_key:
                primary_keys.append(field_name)

            columns_definitions.append(col_def)

            if field_info.foreign_key:
                foreign_keys.append(
                    SQLiteConstraintsTranslator.translate_foreign_key_constraint(
                        field_info
                    )
                )

        if primary_keys:
            columns_definitions.append(f"PRIMARY KEY ({', '.join(primary_keys)})")

        full_table_definition = ", ".join(columns_definitions + foreign_keys)

        raw_sql = f"CREATE TABLE {operation.table_name} ({full_table_definition});"

        return raw_sql

    @staticmethod
    def translate_drop_table_operation(operation: DropTableOperation) -> str:
        return f"DROP TABLE {operation.table_name};"


def get_sqlite_sql_type(python_type: Type) -> str:
    mapping = {
        int: "INTEGER",
        str: "TEXT",
        float: "REAL",
        bool: "INTEGER",
        dict: "TEXT",
    }
    if get_origin(python_type):
        return mapping.get(python_type.__args__[0], "TEXT")
    return mapping.get(python_type, "TEXT")
