from abc import ABC
from zprp_orm_group_1_2024z.migrations.core.generators.interfaces import (
    BaseColumnTranslator,
)
from zprp_orm_group_1_2024z.migrations.core.generators.sqlite3.constraints import (
    Sqlite3ConstraintsTranslator,
)
from zprp_orm_group_1_2024z.migrations.core.operations.column_operations import (
    AddColumnOperation,
    BaseColumn,
    DeleteColumnOperation,
    OperationType,
)
from zprp_orm_group_1_2024z.migrations.core.operations.constraint_operation import (
    Constraint,
    ForeignKeyConstraint,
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
        column_sql = _translate_column_definition(
            operation.column,
            operation.column.column_constraints,
        )
        raw_sql = f"ALTER TABLE {operation.table.name} ADD COLUMN {column_sql}"
        raw_sql += _translate_reference(operation)
        raw_sql += _translate_check(operation)

        return f"{raw_sql};"

    @staticmethod
    def translate_delete_column_operation(operation: DeleteColumnOperation) -> str:
        return f"ALTER TABLE {operation.table.__tablename__} DROP COLUMN {operation.column.name};"


# TODO: Im not sure should i use those here or put them in the class
def _translate_column_definition(
    col: BaseColumn, col_constraints: list[Constraint]
) -> str:
    raw_sql = f"{col.name} {col.data_type}"
    for constraint in col_constraints:
        raw_sql += f" {Sqlite3ConstraintsTranslator.translate(constraint)}"
    return raw_sql


def _translate_reference(operation: AddColumnOperation) -> str:
    # NOTE: we're not using here Sqlite3ConstraintsTranslator.translate_foreign_key_constraint because it puts "FOREIGN KEY" in front of the sql query
    if operation.related_foreign_key is None:
        return ""

    referenced_col = operation.related_foreign_key.column_mapping[operation.column.name]
    foreign_key_sql = f"REFERENCES {operation.related_foreign_key.referenced_table} ({referenced_col})"
    return f" {foreign_key_sql}"


def _translate_check(operation: AddColumnOperation) -> str:
    if operation.related_check is None:
        return ""
    check_constraint_sql = Sqlite3ConstraintsTranslator.translate(
        operation.related_check
    )
    return f" {check_constraint_sql}"
