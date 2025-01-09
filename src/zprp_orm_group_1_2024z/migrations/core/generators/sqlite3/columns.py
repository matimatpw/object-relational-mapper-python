from abc import ABC
from zprp_orm_group_1_2024z.migrations.core.generators.interfaces import (
    BaseColumnTranslator,
)
from zprp_orm_group_1_2024z.migrations.core.operations.column_operations import (
    AddColumnOperation,
    DeleteColumnOperation,
    OperationType,
)


class Sqlite3ColumnTranslator(BaseColumnTranslator):

    translation_map = {
        OperationType.CREATE: lambda operation: Sqlite3ColumnTranslator.translate_add_column_operation(
            operation
        ),
        OperationType.DELETE: lambda operation: Sqlite3ColumnTranslator.translate_delete_column_operation(
            operation
        ),
    }

    @staticmethod
    def translate_add_column_operation(operation: AddColumnOperation) -> str:
        return f"ALTER TABLE {operation.table.__tablename__} ADD COLUMN {operation.column.name} {operation.column.data_type}"

    @staticmethod
    def translate_delete_column_operation(operation: DeleteColumnOperation) -> str:
        return f"ALTER TABLE {operation.table.__tablename__} DROP COLUMN {operation.column.name};"
