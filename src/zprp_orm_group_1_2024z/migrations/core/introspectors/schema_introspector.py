from collections import defaultdict, deque
from types import UnionType
from typing import get_args
from zprp_orm_group_1_2024z.migrations.core.models.project_state import ProjectState
from zprp_orm_group_1_2024z.migrations.core.operations.column_operations import (
    AddColumnOperation,
    AlterColumnOperation,
    ColumnOperation,
    DeleteColumnOperation,
)
from zprp_orm_group_1_2024z.migrations.core.operations.operation import Operation
from zprp_orm_group_1_2024z.migrations.core.operations.table_operations import (
    CreateTableOperation,
    DropTableOperation,
    TableOperation,
)
from zprp_orm_group_1_2024z.models.BaseModel import BaseModel
from zprp_orm_group_1_2024z.models.Field import FieldInfo


class SchemaIntrospector:

    def __init__(self):
        pass

    def get_operations(self, project_state: ProjectState, new_models: list[BaseModel]):
        old_models_schema = project_state.models
        new_models_schema = self._get_models_schema(new_models)

        # print("\nup")
        apply_operations: list[Operation] = self._compare_models_schemas(
            old_models_schema, new_models_schema
        )
        # print("down\n")
        down_operations: list[Operation] = self._compare_models_schemas(
            new_models_schema, old_models_schema
        )

        return (apply_operations, down_operations)

    def _compare_models_schemas(
        self,
        old_models: dict[str, dict[str, FieldInfo]],
        new_models: dict[str, dict[str, FieldInfo]],
    ):
        operations: list[Operation] = []

        all_tables: list[str] = list(set(old_models.keys()).union(new_models.keys()))

        for table_name in all_tables:
            if table_name not in old_models:
                operations.append(
                    CreateTableOperation(table_name, new_models[table_name])
                )
            elif table_name in old_models and table_name not in new_models:
                operations.append(
                    DropTableOperation(table_name, old_models[table_name])
                )
            else:
                old_columns = old_models[table_name]
                new_columns = new_models[table_name]
                all_columns = list(set(old_columns.keys()).union(new_columns.keys()))
                for column_name in all_columns:
                    if column_name not in old_columns:
                        new_column: FieldInfo = new_columns[column_name]
                        operations.append(
                            AddColumnOperation(table_name, column_name, new_column)
                        )
                    elif column_name in old_columns and column_name not in new_columns:
                        old_column: FieldInfo = old_columns[column_name]
                        operations.append(
                            DeleteColumnOperation(table_name, column_name, old_column)
                        )
                    else:
                        old_column: FieldInfo = old_columns[column_name]
                        new_column: FieldInfo = new_columns[column_name]
                        field_info: FieldInfo = self._get_differences_between_columns(
                            old_column, new_column
                        )
                        if field_info is not None:
                            operations.append(
                                AlterColumnOperation(
                                    table_name, column_name, field_info
                                )
                            )

        return self._sort_operations(operations)

    def _get_differences_between_columns(
        self, old_column: FieldInfo, new_column: FieldInfo
    ):
        diff = {
            "annotation": None,
            "nullable": None,
            "primary_key": None,
            "foreign_key": None,
            "ondelete": None,
            "unique": None,
        }
        if new_column.annotation != old_column.annotation:
            diff["annotation"] = new_column.annotation
        if new_column.nullable != old_column.nullable:
            diff["nullable"] = not old_column.nullable
        if new_column.primary_key != old_column.primary_key:
            diff["primary_key"] = not old_column.primary_key
        if new_column.foreign_key != old_column.foreign_key:
            diff["foreign_key"] = (
                new_column.foreign_key if new_column.foreign_key is not None else False
            )
        if new_column.ondelete != old_column.ondelete:
            diff["ondelete"] = new_column.ondelete
        if new_column.unique != old_column.unique:
            diff["unique"] = not old_column.unique

        if all(value is None for value in diff.values()):
            return None

        # if new_column.field_name == "field1":
        #     print(diff["annotation"], new_column.annotation, old_column.annotation)

        return FieldInfo(
            field_name=new_column.field_name,
            annotation=diff["annotation"],
            nullable=diff["nullable"],
            primary_key=diff["primary_key"],
            foreign_key=diff["foreign_key"],
            ondelete=diff["ondelete"],
            unique=diff["unique"],
        )

    def _get_models_schema(
        self, new_models: list[BaseModel]
    ) -> dict[str, dict[str, FieldInfo]]:
        new_models_schema = {}
        for model in new_models:
            new_models_schema[model.__tablename__] = {}
            fields = model.db_fields()
            for column_name, field_info in fields.items():
                if isinstance(field_info.annotation, UnionType):
                    non_none_types = tuple(
                        arg
                        for arg in get_args(field_info.annotation)
                        if arg is not type(None)
                    )
                    field_info.annotation = non_none_types[0]
                new_models_schema[model.__tablename__][column_name] = field_info
        return new_models_schema

    def _sort_operations(self, operations: list[Operation]):
        first_order_operations = [
            operation
            for operation in operations
            if isinstance(operation, DeleteColumnOperation)
            or isinstance(operation, DropTableOperation)
        ]

        second_order_operations = [
            operation
            for operation in operations
            if not isinstance(operation, DeleteColumnOperation)
            and not isinstance(operation, DropTableOperation)
        ]

        first_order_operations = self._sort_operations_part(
            first_order_operations, True
        )
        second_order_operations = self._sort_operations_part(
            second_order_operations, False
        )

        # print("deletes", first_order_operations)
        # print("creates", second_order_operations)
        # print("\n")

        first_order_operations.extend(second_order_operations)

        return first_order_operations

    def _sort_operations_part(self, operations: list[Operation], is_deleting: bool):
        dependencies: dict[str, set[str]] = defaultdict(set)
        indegree: dict[str, int] = {}

        for op in operations:
            if isinstance(op, TableOperation):
                for field_info in op.fields.values():
                    foreign_key_table = (
                        field_info.foreign_key.split(".")[0]
                        if field_info.foreign_key
                        else None
                    )
                    if foreign_key_table:
                        dependencies[op.table_name].add(foreign_key_table)
            elif isinstance(op, ColumnOperation):
                foreign_key_table = (
                    op.field_info.foreign_key.split(".")[0]
                    if op.field_info.foreign_key
                    else None
                )
                if foreign_key_table:
                    dependencies[op.table_name].add(foreign_key_table)

            if op.table_name not in indegree:
                indegree[op.table_name] = 0

        for table, refs in dependencies.items():
            for ref_table in refs:
                if ref_table in indegree:
                    indegree[ref_table] += 1

        # print(dependencies)
        # print(indegree)

        table_operations_map: dict[str, list[Operation]] = defaultdict(list)
        for op in operations:
            table_operations_map[op.table_name].append(op)

        queue = deque([table for table, deg in indegree.items() if deg == 0])

        sorted_operations: list[Operation] = []
        processed_operations: list[Operation] = []

        while queue:
            current_table = queue.popleft()

            for operation in table_operations_map[current_table]:
                sorted_operations.append(operation)

            processed_operations.extend(table_operations_map[current_table])

            for ref_table in dependencies[current_table]:
                if ref_table in indegree:
                    indegree[ref_table] -= 1
                    if indegree[ref_table] == 0:
                        queue.append(ref_table)

        if not is_deleting:
            sorted_operations.reverse()
        remaining_operations = [
            op for op in operations if op not in processed_operations
        ]
        sorted_operations.extend(remaining_operations)

        return sorted_operations
