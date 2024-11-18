import sqlite3
from typing import Any, Generic, List, Optional, Type, TypeVar

from pydantic import BaseModel

from zprp_orm_group_1_2024z.managers.i_base_manager import BaseManagerInterface

T = TypeVar("T", bound=BaseModel)


class SQLiteBaseManager(Generic[T], BaseManagerInterface):
    connection = None

    def __init__(self):
        pass

    @classmethod
    def set_connection(cls, database_path: str):
        """Sets up the connection to the SQLite database."""
        if cls.connection is None:
            cls.connection = sqlite3.connect(database_path)
            cls.connection.row_factory = (
                sqlite3.Row
            )  # Enables dict-like access for rows

    def select(self, *fields: str, **conditions) -> List[BaseModel]:
        fields_str = ", ".join(fields) if fields else "*"
        sql = f"SELECT {fields_str} FROM {self.model.__tablename__}"

        if conditions:
            condition_string = " AND ".join([f"{k} = ?" for k in conditions.keys()])
            sql += f" WHERE {condition_string}"

        with self.connection.cursor() as cursor:
            cursor.execute(sql, tuple(conditions.values()))
            rows = cursor.fetchall()
            return [self.model(**dict(row)) for row in rows]

    def insert(self, **data) -> T:
        columns = ", ".join(data.keys())
        placeholders = ", ".join(["?"] * len(data))
        sql = f"INSERT INTO {self.model.__tablename__} ({columns}) VALUES ({placeholders})"

        with self.connection.cursor() as cursor:
            cursor.execute(sql, tuple(data.values()))
            self.connection.commit()
            row_id = cursor.lastrowid
            return self.select(id=row_id)[0]  # Retrieve the inserted row

    def update(self, obj_id: Any, **data) -> Optional[T]:
        set_clause = ", ".join([f"{k} = ?" for k in data.keys()])
        sql = f"UPDATE {self.model.__tablename__} SET {set_clause} WHERE id = ?"

        with self.connection.cursor() as cursor:
            cursor.execute(sql, tuple(data.values()) + (obj_id,))
            self.connection.commit()
            return self.select(id=obj_id)[0] if cursor.rowcount > 0 else None

    def delete_all(self) -> bool:
        sql = f"DELETE FROM {self.model.__tablename__}"

        with self.connection.cursor() as cursor:
            cursor.execute(sql)
            self.connection.commit()
            return cursor.rowcount > 0

    def delete_one(self, obj_id: Any) -> bool:
        sql = f"DELETE FROM {self.model.__tablename__} WHERE id = ?"

        with self.connection.cursor() as cursor:
            cursor.execute(sql, (obj_id,))
            self.connection.commit()
            return cursor.rowcount > 0

    def create_table(self, model):
        """Creates the table for the given model."""
        columns = []
        for field, field_type in model.__annotations__.items():
            sql_type = self.get_sql_type(field_type)
            if field == "id":
                sql_type += " PRIMARY KEY AUTOINCREMENT"
            columns.append(f"{field} {sql_type}")

        columns_str = ", ".join(columns)
        sql = f"CREATE TABLE IF NOT EXISTS {model.__tablename__} ({columns_str})"

        # with self.connection.cursor() as cursor:
        #     cursor.execute(sql)
        #     self.connection.commit()

        cursor = self.connection.cursor()  # Get the cursor
        cursor.execute(sql)  # Execute the SQL
        self.connection.commit()  # Commit the transaction
        cursor.close()  # Close the cursor manually

    @staticmethod
    def get_sql_type(python_type: Type) -> str:
        """Converts a Python type to an SQL type."""
        mapping = {
            int: "INTEGER",
            str: "TEXT",
            float: "REAL",
            bool: "BOOLEAN",
            dict: "TEXT",  # SQLite lacks a JSON type natively
        }
        return mapping.get(python_type, "TEXT")

    def check_tables(self):
        """Checks and prints out the names of all tables in the SQLite database."""
        cursor = self.connection.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = cursor.fetchall()
        print("Tables in the database:")
        for table in tables:
            print(table[0])
        cursor.close()
