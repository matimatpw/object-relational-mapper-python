from datetime import datetime
from typing import Type, get_origin


class SqliteUtils:

    @staticmethod
    def get_sql_type(python_type: Type) -> str:
        """Converts a Python type to an SQL type."""
        mapping = {
            int: "INTEGER",
            str: "TEXT",
            float: "REAL",
            bool: "BOOLEAN",
            dict: "TEXT",
        }
        if get_origin(python_type):
            return mapping.get(python_type.__args__[0], "TEXT")
        return mapping.get(python_type, "TEXT") + " NOT NULL"

    @staticmethod
    def get_python_type(sql_type: str):
        mapping = {
            "INTEGER": int,
            "TEXT": str,
            "REAL": float,
            "NUMERIC": float,
            "BOOLEAN": bool,
            "DATETIME": datetime,
        }
        return mapping.get(sql_type.upper())
