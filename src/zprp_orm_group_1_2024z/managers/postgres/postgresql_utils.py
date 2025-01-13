from datetime import datetime
from typing import Type, get_origin

from zprp_orm_group_1_2024z.models.Field import FieldInfo


class PostgresqlUtils:

    @staticmethod
    def get_column_decorators(field_info: FieldInfo):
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

    @staticmethod
    def get_sql_type(python_type: Type) -> str:
        """Converts a Python type to an SQL type."""
        mapping = {
            int: "INTEGER",
            str: "TEXT",
            float: "REAL",
            bool: "BOOLEAN",
            dict: "JSON",
            datetime: "TIMESTAMP DEFAULT CURRENT_TIMESTAMP",
        }
        if get_origin(python_type):
            return mapping.get(python_type.__args__[0], "TEXT")
        return mapping.get(python_type, "TEXT")

    @staticmethod
    def get_python_type(sql_type: str) -> Type:
        """Converts sql type to Python type"""
        mapping = {
            "integer": int,
            "text": str,
            "real": float,
            "boolean": bool,
            "json": dict,
            "timestamp without time zone": datetime,
        }
        return mapping.get(sql_type)
