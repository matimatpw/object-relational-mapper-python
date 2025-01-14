from datetime import datetime
from typing import Type, get_origin
from zprp_orm_group_1_2024z.models.Field import FieldInfo


class MySqlUtils:

    @staticmethod
    def get_column_decorators(field_info: FieldInfo):
        column_decorators: str = ""

        if field_info.primary_key:
            column_decorators += " PRIMARY KEY"
            if not field_info.foreign_key:
                column_decorators += " AUTO_INCREMENT"
        if field_info.foreign_key and field_info.foreign_key != "False":
            referenced_table, referenced_column = field_info.foreign_key.split(".")
            column_decorators += f" FOREIGN KEY REFERENCES {referenced_table}({referenced_column})"

            if field_info.ondelete:
                column_decorators += f" ON DELETE {field_info.ondelete}"
        if field_info.unique:
            column_decorators += " UNIQUE"

        return column_decorators

    @staticmethod
    def get_sql_type(python_type: Type) -> str:
        """Converts a Python type to an SQL type."""
        mapping = {
            int: "INT",
            str: "VARCHAR(255)",
            float: "REAL",
            bool: "BOOLEAN",
            dict: "TEXT",
        }
        if get_origin(python_type):
            return mapping.get(python_type.__args__[0], "TEXT")
        return mapping.get(python_type, "VARCHAR(255)")

    @staticmethod
    def get_python_type(sql_type: str):
        mapping = {
            "INT": int,
            "INTEGER": int,
            "FLOAT": float,
            "DOUBLE": float,
            "DECIMAL": float,
            "VARCHAR": str,
            "TEXT": str,
            "DATETIME": datetime,
            "TIMESTAMP": datetime,
            "BOOLEAN": bool,
        }
        return mapping.get(sql_type.upper())
