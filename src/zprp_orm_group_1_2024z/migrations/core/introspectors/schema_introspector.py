from collections import defaultdict, deque
from zprp_orm_group_1_2024z.migrations.core.models.project_state import ProjectState
from zprp_orm_group_1_2024z.migrations.core.operations.column_operations import AddColumnOperation, AlterColumnOperation, DeleteColumnOperation
from zprp_orm_group_1_2024z.migrations.core.operations.operation import Operation
from zprp_orm_group_1_2024z.migrations.core.operations.table_operations import CreateTableOperation, DropTableOperation
from zprp_orm_group_1_2024z.models.BaseModel import BaseModel
from zprp_orm_group_1_2024z.models.Field import FieldInfo


class SchemaIntrospector:

    def __init__(self):
        pass

    def get_operations(self, project_state: ProjectState, new_models: list[BaseModel]):
        old_models_schema = project_state.models
        new_models_schema = self._get_models_schema(new_models)

        all_sorted_tables: list[str] = self._sort_models_by_dependency(old_models_schema, new_models_schema)

        apply_operations: list[Operation] = self._compare_models_schemas(all_sorted_tables, old_models_schema, new_models_schema)
        down_operations: list[Operation] = self._compare_models_schemas(all_sorted_tables, new_models_schema, old_models_schema)

        return (apply_operations, down_operations)


    def _compare_models_schemas(self, all_tables: list[str], old_models: dict[str, dict[str, FieldInfo]], new_models: dict[str, dict[str, FieldInfo]]):
        operations: list[Operation] = []

        for table_name in all_tables:
            if table_name not in old_models:
                operations.append(CreateTableOperation(table_name, new_models[table_name]))
            elif table_name in old_models and table_name not in new_models:
                operations.append(DropTableOperation(table_name, old_models[table_name]))
            else:
                old_columns = old_models[table_name]
                new_columns = new_models[table_name]
                all_columns = list(set(old_columns.keys()).union(new_columns.keys()))
                for column_name in all_columns:
                    if column_name not in old_columns:
                        new_column: FieldInfo = new_columns[column_name]
                        operations.append(AddColumnOperation(table_name, column_name, new_column))
                    elif column_name in old_columns and column_name not in new_columns:
                        old_column: FieldInfo = old_columns[column_name]
                        operations.append(DeleteColumnOperation(table_name, column_name, old_column))
                    else:
                        old_column: FieldInfo = old_columns[column_name]
                        new_column: FieldInfo = new_columns[column_name]
                        field_info: FieldInfo = self._get_differences_between_columns(old_column, new_column)
                        if field_info is not None:
                            operations.append(AlterColumnOperation(table_name, column_name, field_info))

        return operations

    def _get_differences_between_columns(self, old_column: FieldInfo, new_column: FieldInfo):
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
            diff["foreign_key"] = new_column.foreign_key
        if new_column.ondelete != old_column.ondelete:
            diff["ondelete"] = new_column.ondelete
        if new_column.unique != old_column.unique:
            diff["unique"] = not old_column.unique

        if all(value is None for value in diff.values()):
            return None

        return FieldInfo(field_name=new_column.field_name, annotation=diff["annotation"], nullable=diff["nullable"], primary_key=diff["primary_key"],
                         foreign_key=diff["foreign_key"], ondelete=diff["ondelete"], unique=diff["unique"])


    def _get_models_schema(self, new_models: list[BaseModel]) -> dict[str, dict[str, FieldInfo]]:
        new_models_schema = {}
        for model in new_models:
            new_models_schema[model.__tablename__] = {}
            fields = model.db_fields()
            for column_name, field_info in fields.items():
                new_models_schema[model.__tablename__][column_name] = field_info
        return new_models_schema


    def _sort_models_by_dependency(self, old_models: dict[str, dict[str, FieldInfo]], new_models: dict[str, dict[str, FieldInfo]]) -> list[str]:
        all_tables: list[str] = list(set(old_models.keys()).union(new_models.keys()))

        dependencies: dict[str, set[str]] = defaultdict(set)

        for table_name, fields in {**old_models, **new_models}.items():
            for field_info in fields.values():
                foreign_key_table = field_info.foreign_key.split(".")[0] if field_info.foreign_key else None
                if foreign_key_table:
                    dependencies[table_name].add(foreign_key_table)

        sorted_tables: list[str] = []
        indegree: dict[str, int] = {table: 0 for table in all_tables}

        for table, refs in dependencies.items():
            for ref_table in refs:
                if ref_table in indegree:
                    indegree[ref_table] += 1

        queue = deque([table for table, deg in indegree.items() if deg == 0])

        while queue:
            table = queue.popleft()
            sorted_tables.append(table)

            for ref_table in dependencies[table]:
                indegree[ref_table] -= 1
                if indegree[ref_table] == 0:
                    queue.append(ref_table)

        sorted_tables.reverse()
        remaining_tables = set(all_tables) - set(sorted_tables)
        sorted_tables.extend(remaining_tables)
        return sorted_tables

