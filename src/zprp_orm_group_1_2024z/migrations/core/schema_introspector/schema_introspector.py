from zprp_orm_group_1_2024z.managers.i_base_manager import BaseManagerInterface
from zprp_orm_group_1_2024z.migrations.core.operations.column_operations import AddColumnOperation, AlterColumnOperation, DeleteColumnOperation
from zprp_orm_group_1_2024z.migrations.core.operations.operation import Operation
from zprp_orm_group_1_2024z.migrations.core.operations.table_operations import CreateTableOperation, DropTableOperation
from zprp_orm_group_1_2024z.models.BaseModel import BaseModel
from zprp_orm_group_1_2024z.models.Field import FieldInfo


class SchemaIntrospector:
    engine: BaseManagerInterface = None

    def __init__(self, engine: BaseManagerInterface):
        self.engine = engine

    def compare_models_schemas(self, new_models: list[BaseModel]):
        new_models_dict = {model.__tablename__: model for model in new_models}

        old_models_schema = self.engine.get_tables_schemas()
        new_models_schema = self._get_models_schema(new_models)

        apply_operations: list[Operation] = []
        down_operations: list[Operation] = []

        all_tables: list[str] = list(set(old_models_schema.keys()).union(new_models_schema.keys()))

        for table_name in all_tables:
            if table_name not in old_models_schema:
                new_model: BaseModel = new_models_dict[table_name]
                fields: list[FieldInfo] = [field_info for field_info in new_model.db_fields().items()]
                apply_operations.append(CreateTableOperation(table_name, fields)) # READY
            elif table_name in old_models_schema and table_name not in new_models_schema:
                apply_operations.append(DropTableOperation(table_name)) # READY
            else:
                old_columns = old_models_schema[table_name]
                new_columns = new_models_schema[table_name]
                all_columns = list(set(old_columns.keys()).union(new_columns.keys()))
                for column_name in all_columns:
                    if column_name not in old_columns:
                        new_column: FieldInfo = new_columns[column_name]
                        apply_operations.append(AddColumnOperation(table_name, column_name, new_column)) # READY TODO tutaj chyba jeszcze field info podac trzeba czy nie? @Kacper
                    elif column_name in old_columns and column_name not in new_columns:
                        apply_operations.append(DeleteColumnOperation(table_name, column_name)) # READY

                    else:
                        old_column: FieldInfo = old_columns[column_name]
                        new_column: FieldInfo = new_columns[column_name]
                        field_info: FieldInfo = self.get_differences_between_columns(old_column, new_column)
                        if field_info is not None:
                            apply_operations.append(AlterColumnOperation(table_name, column_name, field_info))

        return (apply_operations, down_operations)

    def get_differences_between_columns(self, old_column: FieldInfo, new_column: FieldInfo):
        diff = {
            "annotation": None,
            "nullable": None,
            "primary_key": None
        }
        if new_column.annotation != old_column.annotation:
            diff["annotation"] = new_column.annotation
        if new_column.nullable != old_column.nullable:
            diff["nullable"] = new_column.nullable
        # if new_column.primary_key != old_column.primary_key:
        #     diff["primary_key"] = new_column.primary_key
        if all(value is None for value in diff.values()):
            return None
        return FieldInfo(annotation=diff["annotation"], nullable=diff["nullable"], primary_key=diff["primary_key"])


    def _get_models_schema(self, new_models: list[BaseModel]):
        new_models_schema = {}
        for model in new_models:
            new_models_schema[model.__tablename__] = {}
            fields = model.db_fields()
            for column_name, field_info in fields.items():
                new_models_schema[model.__tablename__][column_name] = field_info
        return new_models_schema

