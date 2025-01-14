from pydoc import importfile
from typing import List
from zprp_orm_group_1_2024z.migrations.core.models.base_migration import BaseMigration
from zprp_orm_group_1_2024z.migrations.core.models.project_state import ProjectState
from zprp_orm_group_1_2024z.migrations.core.operations.column_operations import (
    AddColumnOperation,
    AlterColumnOperation,
    DeleteColumnOperation,
)
from zprp_orm_group_1_2024z.migrations.core.operations.operation import Operation
from zprp_orm_group_1_2024z.migrations.core.operations.table_operations import (
    CreateTableOperation,
    DropTableOperation,
)
from zprp_orm_group_1_2024z.models.Field import FieldInfo


class MigrationIntrospector:
    migration_folder: str

    def __init__(self, migration_folder: str):
        self.migration_folder = migration_folder

    def get_project_state_schema(self, migration_files: List[str]):
        state: ProjectState = ProjectState()

        for migration_file in migration_files:
            module = importfile(f"{self.migration_folder}/{migration_file}.py")
            migration: BaseMigration = module.Migration()
            operations: list[Operation] = migration.operations_up

            for operation in operations:
                self.handle_operation(state, operation)

        return state

    def handle_operation(self, state: ProjectState, op: Operation):
        models = state.models
        if isinstance(op, CreateTableOperation):
            models[op.table_name] = {
                field_name: field for field_name, field in op.fields.items()
            }
        elif isinstance(op, DropTableOperation):
            del models[op.table_name]
        elif isinstance(op, AddColumnOperation):
            models[op.table_name][op.column_name] = op.field_info
        elif isinstance(op, DeleteColumnOperation):
            del models[op.table_name][op.column_name]
        elif isinstance(op, AlterColumnOperation):
            column: FieldInfo = models[op.table_name][op.column_name]
            models[op.table_name][op.column_name] = combine_field_info(
                column, op.field_info
            )
#             self.update_constraints_for_column(models, op.table_name, op.column_name, op.field_info)

# def update_constraints_for_column(self, models, table_name, column_name, field_info: FieldInfo):
#     """
#     Updates constraints when a column is altered.
#     """
#     if field_info.foreign_key:
#         models[table_name][column_name].foreign_key = field_info.foreign_key
#     if field_info.primary_key:
#         models[table_name][column_name].primary_key = field_info.primary_key
#     if field_info.unique:
#         models[table_name][column_name].unique = field_info.unique

def combine_field_info(field_info: FieldInfo, changes: FieldInfo):
    field_info.field_name = changes.field_name
    if changes.annotation is not None and changes.annotation != field_info.annotation:
        field_info.annotation = changes.annotation
    if changes.nullable is not None and changes.nullable != field_info.nullable:
        field_info.nullable = changes.nullable
    if (
        changes.primary_key is not None
        and changes.primary_key != field_info.primary_key
    ):
        field_info.primary_key = changes.primary_key
    if (
        changes.foreign_key is not None
        and changes.foreign_key != field_info.foreign_key
    ):
        field_info.foreign_key = changes.foreign_key
    if changes.ondelete is not None and changes.ondelete != field_info.ondelete:
        field_info.ondelete = changes.ondelete
    if changes.unique is not None and changes.unique != field_info.unique:
        field_info.unique = changes.unique

    return field_info
