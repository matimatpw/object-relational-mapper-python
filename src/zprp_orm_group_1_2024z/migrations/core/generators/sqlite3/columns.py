from zprp_orm_group_1_2024z.managers.sqlite.sqlite_utils import SqliteUtils
from zprp_orm_group_1_2024z.migrations.core.generators.interfaces import (
    BaseColumnTranslator,
)
import sqlite3
from zprp_orm_group_1_2024z.migrations.core.operations.column_operations import (
    AddColumnOperation,
    DeleteColumnOperation,
    OperationType,
    AlterColumnOperation,
)
from zprp_orm_group_1_2024z.models.Field import FieldInfo

from typing import Type, get_origin


class SQLiteColumnTranslator(BaseColumnTranslator):

    translation_map = {
        OperationType.CREATE: lambda operation: SQLiteColumnTranslator.translate_add_column_operation(
            operation
        ),
        OperationType.DELETE: lambda operation: SQLiteColumnTranslator.translate_delete_column_operation(
            operation
        ),
        OperationType.ALTER: lambda operation: SQLiteColumnTranslator.translate_alter_column_operation(
            operation
        ),
    }

    @staticmethod
    def translate_add_column_operation(operation: AddColumnOperation) -> str:
        field_info = operation.field_info
        column_sql = _translate_column_definition(field_info, operation.column_name)
        raw_sql = f"ALTER TABLE {operation.table_name} ADD COLUMN {column_sql}"
        raw_sql += _translate_reference(field_info)
        # raw_sql += _translate_check(field_info)
        return f"{raw_sql};"

    # @staticmethod
    # def translate_add_column_operation(operation: AddColumnOperation) -> str:
    #     field_info = operation.field_info
    #     column_name = operation.field_info.field_name
    #     column_sql = _translate_column_definition(
    #         operation.column,
    #         operation.column.column_constraints,
    #     )
    #     raw_sql = f"ALTER TABLE {operation.table.__name__} ADD COLUMN {column_sql}"
    #     raw_sql += _translate_reference(operation)
    #     raw_sql += _translate_check(operation)
    #     return f"{raw_sql};"

    @staticmethod
    def translate_delete_column_operation(operation: DeleteColumnOperation) -> str:
        """
        Translates a delete column operation into SQLite-compatible SQL.
        Since SQLite doesn't support dropping columns directly, this method provides a
        script to recreate the table without the column.
        """
        table_name = operation.table_name
        column_name = operation.column_name
        new_table_name = f"{table_name}_new"

        current_columns = get_all_columns(":memory:", table_name)
        columns_to_keep = [col for col in current_columns if col["name"] != column_name]

        columns_definitions = ", ".join(
            [f"{col['name']} {col['type']}" for col in columns_to_keep]
        )
        columns_names = ", ".join([col["name"] for col in columns_to_keep])

        create_new_table_sql = f"CREATE TABLE {new_table_name} ({columns_definitions});"
        copy_data_sql = f"INSERT INTO {new_table_name} ({columns_names}) VALUES (SELECT {columns_names} FROM {table_name});"
        drop_old_table_sql = f"DROP TABLE {table_name};"
        rename_table_sql = f"ALTER TABLE {new_table_name} RENAME TO {table_name};"

        return f"{create_new_table_sql}\n{copy_data_sql}\n{drop_old_table_sql}\n{rename_table_sql}"

    @staticmethod
    def translate_alter_column_operation(operation: AlterColumnOperation) -> list[str]:
        """
        Translates an alter column operation into SQLite-compatible SQL.
        This method provides a script to recreate the table with the modified column.
        """
        table_name = operation.table_name
        new_table_name = f"{table_name}_new"

        new_columns_definitions = operation.new_columns_definitions
        new_columns_names = [col["name"] for col in new_columns_definitions]

        columns_definitions = ", ".join(
            [f"{col['name']} {col['type']}" for col in new_columns_definitions]
        )
        columns_names = ", ".join(new_columns_names)

        create_new_table_sql = f"CREATE TABLE {new_table_name} ({columns_definitions});"
        copy_data_sql = f"INSERT INTO {new_table_name} ({columns_names}) SELECT {columns_names} FROM {table_name};"
        drop_old_table_sql = f"DROP TABLE {table_name};"
        rename_table_sql = f"ALTER TABLE {new_table_name} RENAME TO {table_name};"

        return [
            create_new_table_sql,
            copy_data_sql,
            drop_old_table_sql,
            rename_table_sql,
        ]


def _translate_column_definition(field_info, col_name: str) -> str:
    sql_type = get_sqlite_sql_type(field_info.annotation)
    raw_sql = f"{col_name} {sql_type}"

    if not field_info.nullable:
        raw_sql += " NOT NULL"

    if field_info.unique:
        raw_sql += " UNIQUE"

    if field_info.default is not None:
        raw_sql += f" DEFAULT {field_info.default}"

    return raw_sql


def _translate_reference(field_info: FieldInfo) -> str:
    if field_info.foreign_key is None:
        return ""

    referenced_table, referenced_column = field_info.foreign_key.split(".")

    if referenced_column:
        foreign_key_sql = f"REFERENCES {referenced_table} ({referenced_column})"
        if field_info.ondelete:
            foreign_key_sql += f" ON DELETE {field_info.ondelete}"
        return f" {foreign_key_sql}"

    return ""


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


def get_all_columns(db_path, table_name):
    """
        Inspects the schema of the specified table and retrieves all columns.
            return (
                f"ALTER TABLE {operation.table_name} DROP COLUMN {operation.column_name};"
            )


    def _translate_column_definition(field_info: FieldInfo) -> str:
        sql_type = SqliteUtils.get_sql_type(field_info.annotation)
        raw_sql = f"{field_info.field_name} {sql_type}"

        if not field_info.nullable:
            raw_sql += " NOT NULL"

        if field_info.unique:
            raw_sql += " UNIQUE"

        if field_info.default is not None:
            raw_sql += f" DEFAULT {field_info.default}"

        return raw_sql
        Returns:
            list[dict]: A list of dictionaries containing column information.
                        Each dictionary includes 'name', 'type', 'notnull', 'default_value', and 'primary_key'.
    """
    connection = sqlite3.connect(db_path)
    cursor = connection.cursor()

    try:
        cursor.execute(f"PRAGMA table_info({table_name});")
        columns_info = cursor.fetchall()
        columns = [
            {
                "name": col[1],
                "type": col[2],
                "notnull": col[3],
                "default_value": col[4],
                "primary_key": col[5],
            }
            for col in columns_info
        ]

        return columns

    except sqlite3.Error as e:
        print(f"An error occurred: {e}")
        return []

    finally:
        cursor.close()
        connection.close()
