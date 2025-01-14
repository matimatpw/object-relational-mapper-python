from zprp_orm_group_1_2024z.managers.mysql.mysql_utils import MySqlUtils
from zprp_orm_group_1_2024z.migrations.core.generators.interfaces import (
    BaseColumnTranslator,
)

from zprp_orm_group_1_2024z.models.Field import FieldInfo

from zprp_orm_group_1_2024z.migrations.core.operations.column_operations import (
    AddColumnOperation,
    DeleteColumnOperation,
    OperationType,
    AlterColumnOperation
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
        sql_statement: str = ""
        sql_statement += f"ALTER TABLE `{operation.table_name}`"
        if operation.field_info.foreign_key:
            sql_statement += f"DROP FOREIGN KEY `{operation.table_name}_{operation.field_info.field_name}_fkey`,"
        sql_statement += f"DROP COLUMN `{operation.column_name}`;"
        return sql_statement

    @staticmethod
    def translate_alter_column_operation(operation: AlterColumnOperation) -> list[str]:
        column_name = operation.column_name
        field_info = operation.field_info
        alter_column_sql = []

        col_type = MySqlUtils.get_sql_type(field_info.annotation)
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
            alter_column_sql.append(f"{alter_table_sql} DROP INDEX `{column_name}`")

        if field_info.default is not None:
            default_value = f"'{field_info.default}'" if isinstance(field_info.default, str) else field_info.default
            alter_column_sql.append(f"{alter_table_sql} ALTER COLUMN `{column_name}` SET DEFAULT {default_value}")

        if field_info.foreign_key == "False":
            alter_column_sql.append(f"{alter_table_sql} DROP FOREIGN KEY `{operation.table_name}_{column_name}_fkey`")
        elif field_info.foreign_key:
            referenced_table_name, referenced_column_name = (
                field_info.foreign_key.split(".")
            )
            on_delete = field_info.ondelete if field_info.ondelete else "CASCADE"

            constraint_sql = (
                f"FOREIGN KEY (`{column_name}`) "
                f"REFERENCES `{referenced_table_name}`(`{referenced_column_name}`) "
                f"ON DELETE {on_delete}"
            )

            alter_column_sql.append(f"{alter_table_sql} ADD CONSTRAINT `{operation.table_name}_{column_name}_fkey` {constraint_sql}")

        print(alter_column_sql)

        return alter_column_sql


def _translate_column_definition(field_info, col_name: str) -> str:
    sql_type = MySqlUtils.get_sql_type(field_info.annotation)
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

    referenced_table_name, referenced_column_name = (
    field_info.foreign_key.split(".")
    )
    if referenced_column_name:
        foreign_key_sql = f",ADD CONSTRAINT `{operation.table_name}_{field_info.field_name}_fkey` FOREIGN KEY (`{field_info.field_name}`) REFERENCES `{referenced_table_name}` (`{referenced_column_name}`)"
        if field_info.ondelete:
            foreign_key_sql += f" ON DELETE {field_info.ondelete}"
        return f" {foreign_key_sql}"
    logging.debug(f"{__name__.split('.')[-1]}: foreign_key_sql: {foreign_key_sql}")

    return ""
