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

)

from zprp_orm_group_1_2024z.migrations.core.operations.constraint_operation import (
    Constraint
)

class PostgresColumnTranslator(BaseColumnTranslator):

    translation_map = {
        OperationType.CREATE: lambda operation: PostgresColumnTranslator.translate_add_column_operation(
            operation
        ),
        OperationType.DELETE: lambda operation: PostgresColumnTranslator.translate_delete_column_operation(
            operation
        ),
        #TODO add Operation.Type.ALTER
    }

    @staticmethod
    def translate_add_column_operation(operation: AddColumnOperation) -> str:
        print(operation)
        column_sql = _translate_column_definition(
            operation.field_info,
            [operation.field_info.foreign_key, operation.field_info.unique, operation.field_info.nullable],
        )
        raw_sql = f"ALTER TABLE {operation.table_name} ADD COLUMN {column_sql}"
        # raw_sql += _translate_reference(operation)
        # raw_sql += _translate_check(operation)

        return f"{raw_sql};"

    @staticmethod
    def translate_delete_column_operation(operation: DeleteColumnOperation) -> str:
        # PostgreSQL allows CASCADE to handle dependent objects automatically
        return f"ALTER TABLE {operation.table.__tablename__} DROP COLUMN {operation.column_name} CASCADE;"

# Helper Functions for PostgreSQL

def _translate_column_definition(
    col, col_constraints: list[Constraint]
) -> str:
    raw_sql = f"{col.field_name} {col.data_type}"
    # for constraint in col_constraints:
    #     raw_sql += f" {PostgresConstraintsTranslator.translate(constraint)}"
    return raw_sql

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
