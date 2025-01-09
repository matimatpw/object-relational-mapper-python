from zprp_orm_group_1_2024z.managers.i_base_manager import BaseManagerInterface
from zprp_orm_group_1_2024z.migrations.core.schema_introspector.i_schema_introspector import SchemaIntrospectorInterface
from zprp_orm_group_1_2024z.models.BaseModel import BaseModel


class PostgresqlSchemaIntrospector(SchemaIntrospectorInterface):

    def __init__(self, engine: BaseManagerInterface):
        self.engine = engine

    def compare_models(self, new_models: list[BaseModel]):
        self.engine.get_tables_schemas()

