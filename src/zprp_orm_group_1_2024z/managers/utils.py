from zprp_orm_group_1_2024z.managers.manager_type import ManagerType
from zprp_orm_group_1_2024z.models.BaseModel import BaseModel
from zprp_orm_group_1_2024z.models.Field import FieldInfo

def get_column_decorators(manager_type: ManagerType, fieldInfo: FieldInfo):
    if manager_type == ManagerType.SQLITE:
        return get_sqlite_column_decorators(fieldInfo)
    if manager_type == ManagerType.POSTGRESQL:
        return get_postgresql_column_decorators(fieldInfo)
    if manager_type == ManagerType.MYSQL:
        return get_mysql_column_decorators(fieldInfo)

def get_sqlite_column_decorators(fieldInfo: FieldInfo):
    column_decorators: str = ""
    if fieldInfo.primary_key:
        column_decorators += " PRIMARY KEY"
    if fieldInfo.nullable:
        column_decorators += " NOT NULL"
    if fieldInfo.foreign_key:
        pass
    if fieldInfo.unique:
        pass
    if fieldInfo.ondelete:
        pass
    return column_decorators

def get_postgresql_column_decorators(fieldInfo: FieldInfo):
    column_decorators: str = ""
    if fieldInfo.primary_key:
        column_decorators += " PRIMARY KEY"
    if fieldInfo.nullable:
        column_decorators += " NOT NULL"
    if fieldInfo.foreign_key:
        pass
    if fieldInfo.unique:
        pass
    if fieldInfo.ondelete:
        pass
    return column_decorators

def get_mysql_column_decorators(fieldInfo: FieldInfo):
    column_decorators: str = ""
    if fieldInfo.primary_key:
        column_decorators += " AUTO_INCREMENT PRIMARY KEY"
    if not fieldInfo.nullable:
        column_decorators += " NOT NULL"
    if fieldInfo.foreign_key:
        pass
    if fieldInfo.unique:
        pass
    if fieldInfo.ondelete:
        pass
    return column_decorators


def get_model_primary_key(model: BaseModel):
    for field_name, field_info in model.model_fields.items():
        if getattr(field_info, "primary_key", False):
            return field_name