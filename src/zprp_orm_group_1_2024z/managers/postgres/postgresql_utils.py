from datetime import datetime
from typing import Type, get_origin


class PostgresqlUtils:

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
