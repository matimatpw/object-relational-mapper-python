from zprp_orm_group_1_2024z.migrations.core.generators.interfaces import (
    Translator,
    BaseColumnTranslator,
    UnsupportedColumnOperationError,
)

from zprp_orm_group_1_2024z.migrations.core.generators.postgres.constraints import (
    PostgresConstraintsTranslator,
)

from zprp_orm_group_1_2024z.models.Field import FieldInfo

from zprp_orm_group_1_2024z.migrations.core.operations.column_operations import (
    AddColumnOperation,
    DeleteColumnOperation,
    OperationType,
    ColumnOperation,
    AlterColumnOperation,
)

from typing import Type, get_origin


class PostgresColumnTranslator(BaseColumnTranslator):

    translation_map = {
        OperationType.CREATE: lambda operation: PostgresColumnTranslator.translate_add_column_operation(
            operation
        ),
        OperationType.DELETE: lambda operation: PostgresColumnTranslator.translate_delete_column_operation(
            operation
        ),
        OperationType.ALTER: lambda operation: PostgresColumnTranslator.translate_alter_column_operation(
            operation
        ),
    }

    @staticmethod
    def translate_add_column_operation(operation: AddColumnOperation) -> str:
        field_info = operation.field_info
        column_sql, _ = _translate_column_definition(
            operation.field_info, operation.column_name
        )
        raw_sql = f"ALTER TABLE {operation.table_name} ADD COLUMN {column_sql}"
        raw_sql += _translate_reference(operation, field_info)
        return f"{raw_sql};"

    @staticmethod
    def translate_delete_column_operation(operation: DeleteColumnOperation) -> str:
        # PostgreSQL allows CASCADE to handle dependent objects automatically
        return f"ALTER TABLE {operation.table_name} DROP COLUMN {operation.column_name} CASCADE;"

    @staticmethod
    def translate_alter_column_operation(operation: AlterColumnOperation) -> list[str]:
        field_info = operation.field_info
        column_name = operation.field_info.field_name
        alter_column_sql = []

        col_type = get_postgres_sql_type(field_info.annotation)
        alter_table_sql = f"ALTER TABLE {operation.table_name}"
        if field_info.annotation is not None:
            alter_column_sql.append(
                f"ALTER TABLE {operation.table_name} ALTER COLUMN {column_name} TYPE {col_type} USING {column_name}::{col_type};"
            )

        alter_column_constraints = []

        if field_info.nullable is False:
            alter_column_constraints.append(
                f"{alter_table_sql} ALTER COLUMN {column_name} SET NOT NULL"
            )
        elif field_info.nullable:
            alter_column_constraints.append(
                f"{alter_table_sql} ALTER COLUMN {column_name} DROP NOT NULL"
            )

        if field_info.unique:
            alter_column_constraints.append(
                f"{alter_table_sql} ADD CONSTRAINT {operation.table_name}_{column_name}_key UNIQUE ({column_name})"
            )
        elif field_info.unique is False:
            alter_column_constraints.append(
                f"{alter_table_sql} DROP CONSTRAINT {operation.table_name}_{column_name}_key"
            )

        if field_info.default is not None:
            alter_column_constraints.append(
                f"{alter_table_sql} ALTER COLUMN {column_name} SET DEFAULT {field_info.default}"
            )

        if field_info.foreign_key == "False":
            alter_column_constraints.append(
                f"{alter_table_sql} DROP CONSTRAINT {operation.table_name}_{column_name}_fkey"
            )
        elif field_info.foreign_key:
            referenced_table_name, referenced_column_name = (
                field_info.foreign_key.split(".")
            )
            on_delete = field_info.ondelete if field_info.ondelete else "CASCADE"
            alter_column_constraints.append(
                f"""{alter_table_sql} ADD CONSTRAINT {operation.table_name}_{column_name}_fkey FOREIGN KEY ({field_info.field_name}) REFERENCES {referenced_table_name} ({referenced_column_name}) ON DELETE {on_delete}"""
            )

        final_sql = alter_column_sql + alter_column_constraints
        return final_sql


def _translate_column_definition(field_info, col_name: str) -> str:
    sql_type = get_postgres_sql_type(field_info.annotation)
    raw_sql = f"{col_name} {sql_type}"

    # Add constraints
    if not field_info.nullable:
        raw_sql += " NOT NULL"

    if field_info.unique:
        raw_sql += " UNIQUE"

    if field_info.default is not None:
        raw_sql += f" DEFAULT {field_info.default}"

    return raw_sql, sql_type


# def _translate_column_definition(
#     field_info, col_constraints: list[Constraint], col_name: str
# ) -> str:
#     sql_type = get_postgres_sql_type(field_info.annotation)
#     raw_sql = f"{col_name} {sql_type}"
#     for constraint in col_constraints:
#         raw_sql += f" {PostgresConstraintsTranslator.translate(constraint)}"
#     return raw_sql, sql_type


def _translate_reference(operation: AddColumnOperation, field_info: FieldInfo) -> str:
    if field_info.foreign_key is None:
        return ""

    referenced_table, referenced_column = field_info.foreign_key.split(".")

    if referenced_column:
        foreign_key_sql = f"REFERENCES {referenced_table} ({referenced_column})"
        if field_info.ondelete:
            foreign_key_sql += f" ON DELETE {field_info.ondelete}"
        return f" {foreign_key_sql}"

    return ""


# def _translate_check(operation: AddColumnOperation) -> str:
#     if operation.related_check is None:
#         return ""
#     check_constraint_sql = PostgresConstraintsTranslator.translate(
#         operation.related_check
#     )
#     return f" {check_constraint_sql}"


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
