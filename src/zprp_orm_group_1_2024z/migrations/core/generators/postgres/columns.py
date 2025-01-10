from zprp_orm_group_1_2024z.migrations.core.generators.interfaces import (
    Translator,
    BaseColumnTranslator,
    UnsupportedColumnOperationError
)

from zprp_orm_group_1_2024z.migrations.core.generators.postgres.constraints import (
    PostgresConstraintsTranslator
)

from zprp_orm_group_1_2024z.migrations.core.operations.column_operations import (
    AddColumnOperation,
    DeleteColumnOperation,
    OperationType,
    ColumnOperation,
    AlterColumnOperation
)

from zprp_orm_group_1_2024z.migrations.core.operations.constraint_operation import (
    Constraint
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
        OperationType.ALTER : lambda operation: PostgresColumnTranslator.translate_alter_column_operation(
            operation
        )
    }

    @staticmethod
    def translate_add_column_operation(operation: AddColumnOperation) -> str:
        print(operation)
        print(operation.field_info.annotation)
        column_sql ,_ = _translate_column_definition(
            operation.field_info,
            [operation.field_info.foreign_key, operation.field_info.unique, operation.field_info.nullable],
            operation.column_name
        )
        raw_sql = f"ALTER TABLE {operation.table_name} ADD COLUMN {column_sql}"
        # raw_sql += _translate_reference(operation)
        # raw_sql += _translate_check(operation)

        return f"{raw_sql};"

    @staticmethod
    def translate_delete_column_operation(operation: DeleteColumnOperation) -> str:
        # PostgreSQL allows CASCADE to handle dependent objects automatically
        return f"ALTER TABLE {operation.table_name} DROP COLUMN {operation.column_name} CASCADE;"

    @staticmethod
    def translate_alter_column_operation(operation: AlterColumnOperation) -> str:
        column_name = operation.column_name
        field_info = operation.field_info
        _, col_type = _translate_column_definition(
            field_info,
            [field_info.foreign_key, field_info.unique, field_info.nullable],
            column_name
        )

        # PostgreSQL alter column syntax for type change, constraint additions, etc.
        return f"ALTER TABLE {operation.table_name} ALTER COLUMN {column_name} TYPE {col_type} USING {column_name}::{col_type};"


# Helper Functions for PostgreSQL

def _translate_column_definition(
    field_info, col_constraints: list[Constraint], col_name: str
) -> str:
    sql_type = get_postgres_sql_type(field_info.annotation)
    raw_sql = f"{col_name} {sql_type}"
    # for constraint in col_constraints:
    #     raw_sql += f" {PostgresConstraintsTranslator.translate(constraint)}"
    return raw_sql, sql_type

def _translate_reference(operation: AddColumnOperation) -> str:
    if operation.related_foreign_key is None:
        return ""

    referenced_col = operation.related_foreign_key.column_mapping[operation.column_name]
    foreign_key_sql = f"REFERENCES {operation.related_foreign_key.referenced_table} ({referenced_col})"
    return f" {foreign_key_sql}"

def _translate_check(operation: AddColumnOperation) -> str:
    if operation.related_check is None:
        return ""
    check_constraint_sql = PostgresConstraintsTranslator.translate(
        operation.related_check
    )
    return f" {check_constraint_sql}"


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
