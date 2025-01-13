from zprp_orm_group_1_2024z.managers.postgres.postgresql_utils import PostgresqlUtils
from zprp_orm_group_1_2024z.migrations.core.generators.interfaces import (
    BaseColumnTranslator,
)

from zprp_orm_group_1_2024z.models.Field import FieldInfo

from zprp_orm_group_1_2024z.migrations.core.operations.column_operations import (
    AddColumnOperation,
    DeleteColumnOperation,
    OperationType,
    AlterColumnOperation,
)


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
        raw_sql += _translate_reference(field_info)
        return f"{raw_sql};"

    @staticmethod
    def translate_delete_column_operation(operation: DeleteColumnOperation) -> str:
        return f"ALTER TABLE {operation.table_name} DROP COLUMN {operation.column_name} CASCADE;"

    @staticmethod
    def translate_alter_column_operation(operation: AlterColumnOperation) -> list[str]:
        field_info = operation.field_info
        column_name = operation.field_info.field_name
        alter_column_sql = []

        col_type = PostgresqlUtils.get_sql_type(field_info.annotation)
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
    sql_type = PostgresqlUtils.get_sql_type(field_info.annotation)
    raw_sql = f"{col_name} {sql_type}"

    if not field_info.nullable:
        raw_sql += " NOT NULL"

    if field_info.unique:
        raw_sql += " UNIQUE"

    if field_info.default is not None:
        raw_sql += f" DEFAULT {field_info.default}"

    return raw_sql, sql_type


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
