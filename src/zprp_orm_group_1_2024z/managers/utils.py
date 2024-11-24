from typing import Union
from zprp_orm_group_1_2024z.managers.manager_type import ManagerType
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

    # Handling the Primary Key with AUTO_INCREMENT (specific to MySQL)
    if field_info.primary_key:
        column_decorators += " PRIMARY KEY"
        if not field_info.foreign_key:  # AUTO_INCREMENT is typically used with primary keys, not foreign keys
            column_decorators = column_decorators  # Remove extra spaces
            column_decorators += " AUTO_INCREMENT"

    # Handling Foreign Key
    if field_info.foreign_key:
        table_name, column_name = field_info.foreign_key.split(".")
        # column_decorators += f" FOREIGN KEY ({field_name}) REFERENCES {table_name}({column_name})"
        column_decorators += f" FOREIGN KEY REFERENCES {table_name}({column_name})"

        # Handling ON DELETE action
        if field_info.ondelete:
            column_decorators += f" ON DELETE {field_info.ondelete.upper()}"

    # Handling Unique constraint
    if field_info.unique:
        column_decorators += " UNIQUE"

    return column_decorators


def get_model_primary_key(model: BaseModel):
    for field_name, field_info in model.model_fields.items():
        if getattr(field_info, "primary_key", False):
            return field_name