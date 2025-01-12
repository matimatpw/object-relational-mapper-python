from zprp_orm_group_1_2024z.migrations.core.generators.interfaces import (
    Translator,
    BaseColumnTranslator,
    UnsupportedColumnOperationError
)

from zprp_orm_group_1_2024z.migrations.core.generators.postgres.constraints import (
    PostgresConstraintsTranslator
)

from zprp_orm_group_1_2024z.models.Field import FieldInfo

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
        field_info = operation.field_info
        column_sql ,_ = _translate_column_definition(
            operation.field_info,
            [operation.field_info.foreign_key, operation.field_info.unique, operation.field_info.nullable],
            operation.column_name
        )
        raw_sql = f"ALTER TABLE {operation.table_name} ADD COLUMN {column_sql}"
        raw_sql += _translate_reference(operation, field_info)
        # raw_sql += _translate_check(operation)
        print(f"{raw_sql};")
        return f"{raw_sql};"

    @staticmethod
    def translate_delete_column_operation(operation: DeleteColumnOperation) -> str:
        # field_info = operation.field_info
        # PostgreSQL allows CASCADE to handle dependent objects automatically
        print("SQL -> " ,f"ALTER TABLE {operation.table_name} DROP COLUMN {operation.column_name} CASCADE;")
        return f"ALTER TABLE {operation.table_name} DROP COLUMN {operation.column_name} CASCADE;"

    @staticmethod
    def translate_alter_column_operation(operation: AlterColumnOperation) -> str:
        column_name = operation.column_name
        field_info = operation.field_info
        _, col_type = _translate_column_definition(
            field_info,
            operation.get_related_foreign_keys(field_info) ,#here hehehehehhehee returns None
            column_name
        )

        print("SQL -> " ,f"ALTER TABLE {operation.table_name} ALTER COLUMN {column_name} TYPE {col_type};")
        # PostgreSQL alter column syntax for type change, constraint additions, etc.
        return f"ALTER TABLE {operation.table_name} ALTER COLUMN {column_name} TYPE {col_type} USING {column_name}::{col_type};"


# Helper Functions for PostgreSQL

def _translate_column_definition(
    field_info, col_constraints: list[Constraint], col_name: str
) -> str:
    sql_type = get_postgres_sql_type(field_info.annotation)
    raw_sql = f"{col_name} {sql_type}"
    # - disabled constraints for now
    # for constraint in col_constraints:
    #     raw_sql += f" {PostgresConstraintsTranslator.translate(constraint)}"
    return raw_sql, sql_type

def _translate_reference(operation: AddColumnOperation, field_info: FieldInfo) -> str:
    if field_info.foreign_key is None:
        return ""

    foreign_key_info = field_info.foreign_key
    referenced_table = foreign_key_info.referenced_table
    referenced_column = foreign_key_info.column_mapping.get(operation.column_name)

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
