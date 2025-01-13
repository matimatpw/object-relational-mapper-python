from datetime import datetime
from typing import Type, get_origin


class MySqlUtils:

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
