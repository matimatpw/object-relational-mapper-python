from typing import Type
from zprp_orm_group_1_2024z.managers.i_base_manager import BaseManagerInterface
from zprp_orm_group_1_2024z.managers.manager_type import ManagerType
from zprp_orm_group_1_2024z.migrations.core.operations.constraint_operation import ConstraintType
from zprp_orm_group_1_2024z.models.BaseModel import BaseModel
from zprp_orm_group_1_2024z.models.Field import FieldInfo


def get_column_decorators(manager_type: ManagerType, field_info: FieldInfo):
    if manager_type == ManagerType.SQLITE:
        return get_sqlite_column_decorators(field_info)
    if manager_type == ManagerType.POSTGRESQL:
        return get_postgresql_column_decorators(field_info)
    if manager_type == ManagerType.MYSQL:
        return get_mysql_column_decorators(field_info)


def get_sqlite_column_decorators(field_info: FieldInfo):
    """
    Generate SQLite column decorators based on field attributes.

    Args:
        field_info (FieldInfo): Information about the field, such as primary_key, foreign_key, unique, and ondelete.

    Returns:
        str: The SQLite column decorators string.
    """
    column_decorators: str = ""

    if field_info.primary_key:
        column_decorators += " PRIMARY KEY"

    if field_info.foreign_key:
        table_name, column_name = field_info.foreign_key.split(".")
        column_decorators += f" REFERENCES {table_name}({column_name})"
        if field_info.ondelete:
            column_decorators += f" ON DELETE {field_info.ondelete.upper()}"
    if field_info.unique:
        column_decorators += " UNIQUE"

    return column_decorators


def get_postgresql_column_decorators(field_info: FieldInfo):
    column_decorators: str = ""

    if field_info.primary_key:
        column_decorators += " PRIMARY KEY"
    if field_info.foreign_key:
        table_name, column_name = field_info.foreign_key.split(".")
        column_decorators += f" REFERENCES {table_name}({column_name})"
        if field_info.ondelete:
            column_decorators += f" ON DELETE {field_info.ondelete.upper()}"
    if field_info.unique:
        column_decorators += " UNIQUE"

    return column_decorators


def get_mysql_column_decorators(field_info: FieldInfo):
    column_decorators: str = ""

    if field_info.primary_key:
        column_decorators += " PRIMARY KEY"
        if not field_info.foreign_key:
            column_decorators += " AUTO_INCREMENT"
    if field_info.foreign_key:
        pass
    if field_info.unique:
        column_decorators += " UNIQUE"

    return column_decorators


def get_model_primary_key(model: BaseModel):
    for field_name, field_info in model.model_fields.items():
        if getattr(field_info, "primary_key", False):
            return field_name


def convert_database_schema_to_field_info(engine: BaseManagerInterface, database_schema) -> FieldInfo:
    table_name, column_name, data_type, nullable, constraint_type = database_schema
    data_type: Type = engine.get_python_type(data_type.upper())
    nullable: bool = True if nullable == "YES" else False
    # constraint_type = ConstraintType.PRIMARY_KEY if constraint_type == "PRIMARY_KEY" else None
    return FieldInfo(field_name=column_name, annotation=data_type, nullable=nullable)


