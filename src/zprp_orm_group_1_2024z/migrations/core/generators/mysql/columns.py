from zprp_orm_group_1_2024z.migrations.core.generators.interfaces import (
    Translator,
    BaseColumnTranslator,
    UnsupportedColumnOperationError
)

from zprp_orm_group_1_2024z.migrations.core.generators.mysql.constraints import (
    MySQLConstraintsTranslator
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
import logging

class MySQLColumnTranslator(BaseColumnTranslator):

    translation_map = {
        OperationType.CREATE: lambda operation: MySQLColumnTranslator.translate_add_column_operation(
            operation
        ),
        OperationType.DELETE: lambda operation: MySQLColumnTranslator.translate_delete_column_operation(
            operation
        ),
        OperationType.ALTER: lambda operation: MySQLColumnTranslator.translate_alter_column_operation(
            operation
        )
    }

    @staticmethod
    def translate_add_column_operation(operation: AddColumnOperation) -> str:
        field_info = operation.field_info
        column_sql, _ = _translate_column_definition(
            operation.field_info,
            operation.column_name
        )
        raw_sql = f"ALTER TABLE `{operation.table_name}` ADD COLUMN {column_sql}"
        raw_sql += _translate_reference(operation, field_info)
        return f"{raw_sql};"

    @staticmethod
    def translate_delete_column_operation(operation: DeleteColumnOperation) -> str:
        return f"ALTER TABLE `{operation.table_name}` DROP COLUMN `{operation.column_name}`;"

    @staticmethod
    def translate_alter_column_operation(operation: AlterColumnOperation) -> list[str]:
        column_name = operation.column_name
        field_info = operation.field_info
        alter_column_sql = []

        col_type = get_mysql_sql_type(field_info.annotation)
        alter_table_sql = f"ALTER TABLE `{operation.table_name}`"

        if field_info.annotation is not None:
            alter_column_sql.append(f"{alter_table_sql} MODIFY COLUMN `{column_name}` {col_type}")

        if field_info.nullable is False:
            alter_column_sql.append(f"{alter_table_sql} MODIFY COLUMN `{column_name}` {col_type} NOT NULL")
        elif field_info.nullable:
            alter_column_sql.append(f"{alter_table_sql} MODIFY COLUMN `{column_name}` {col_type} NULL")

        if field_info.unique:
            alter_column_sql.append(f"{alter_table_sql} ADD UNIQUE (`{column_name}`)")
        elif field_info.unique is False:
            alter_column_sql.append(f"{alter_table_sql} DROP INDEX `{column_name}_unique`")

        if field_info.default is not None:
            default_value = f"'{field_info.default}'" if isinstance(field_info.default, str) else field_info.default
            alter_column_sql.append(f"{alter_table_sql} ALTER COLUMN `{column_name}` SET DEFAULT {default_value}")

        col_constraints = operation.get_related_foreign_keys(field_info, column_name)
        logging.debug(f"{__name__.split('.'[-1])}: Constraints: {col_constraints}")
        for constraint in col_constraints:
            alter_column_sql.append(f"{alter_table_sql} ADD CONSTRAINT `{column_name}_fkey` {constraint}")

        return alter_column_sql


def _translate_column_definition(field_info, col_name: str) -> str:
    sql_type = get_mysql_sql_type(field_info.annotation)
    raw_sql = f"`{col_name}` {sql_type}"

    if not field_info.nullable:
        raw_sql += " NOT NULL"

    if field_info.unique:
        raw_sql += " UNIQUE"

    if field_info.default is not None:
        default_value = f"'{field_info.default}'" if isinstance(field_info.default, str) else field_info.default
        raw_sql += f" DEFAULT {default_value}"

    return raw_sql, sql_type


def _translate_reference(operation: AddColumnOperation, field_info: FieldInfo) -> str:
    logging.debug(f"{__name__.split('.')[-1]}: FK-info: {field_info.foreign_key}")
    if field_info.foreign_key is None:
        return ""

    foreign_key_info = field_info.foreign_key
    referenced_table = foreign_key_info.referenced_table
    referenced_column = foreign_key_info.column_mapping.get(operation.column_name)

    if referenced_column:
        foreign_key_sql = f"REFERENCES `{referenced_table}` (`{referenced_column}`)"
        if field_info.ondelete:
            foreign_key_sql += f" ON DELETE {field_info.ondelete}"
        return f" {foreign_key_sql}"

    return ""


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
