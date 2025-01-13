from zprp_orm_group_1_2024z.managers.manager_type import ManagerType
from zprp_orm_group_1_2024z.managers.mysql.mysql_utils import MySqlUtils
from zprp_orm_group_1_2024z.managers.postgres.postgresql_utils import PostgresqlUtils
from zprp_orm_group_1_2024z.managers.sqlite.sqlite_utils import SqliteUtils
from zprp_orm_group_1_2024z.models.BaseModel import BaseModel
from zprp_orm_group_1_2024z.models.Field import FieldInfo


def get_column_decorators(manager_type: ManagerType, field_info: FieldInfo):
    if manager_type == ManagerType.SQLITE:
        return SqliteUtils.get_column_decorators(field_info)
    if manager_type == ManagerType.POSTGRESQL:
        return PostgresqlUtils.get_column_decorators(field_info)
    if manager_type == ManagerType.MYSQL:
        return MySqlUtils.get_column_decorators(field_info)


def get_model_primary_key(model: BaseModel):
    for field_name, field_info in model.model_fields.items():
        if getattr(field_info, "primary_key", False):
            return field_name
