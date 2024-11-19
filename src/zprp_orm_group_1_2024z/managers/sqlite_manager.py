import sqlite3
from typing import Any, Generic, List, Optional, Type, TypeVar

import logging
from pydantic import BaseModel

from zprp_orm_group_1_2024z.managers.i_base_manager import BaseManagerInterface
from zprp_orm_group_1_2024z.models.Types import PrimaryKey

T = TypeVar("T", bound=BaseModel)

logging.basicConfig(level=logging.DEBUG)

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

    def select(self, model, *fields: str, **conditions):
        """
        Select records from the database.
        Args:
            model: The model class representing the table.
            fields: Optional field names to retrieve (defaults to all fields).
            conditions: Conditions for the WHERE clause.
        Returns:
            A list of instances of the model class populated with the selected data.
        """
        fields_str = ", ".join(fields) if fields else "*"
        sql = f"SELECT {fields_str} FROM {model.__tablename__}"

        # Add conditions to the WHERE clause
        if conditions:
            condition_string = " AND ".join([f"{k} = ?" for k in conditions.keys()])
            sql += f" WHERE {condition_string}"

        cursor = self.connection.cursor()
        cursor.execute(sql, tuple(conditions.values()))
        rows = cursor.fetchall()
        cursor.close()

        # Fetch column names from the cursor description
        column_names = [description[0] for description in cursor.description]

        # Map rows to model instances
        result = []
        for row in rows:
            row_dict = dict(zip(column_names, row))
            result.append(model(**row_dict))

        return result

    def insert(self, model) -> T:
        columns = ", ".join(vars(model).keys())
        placeholders = ", ".join(["?"] * len(vars(model)))
        sql = f"INSERT INTO {model.__tablename__} ({columns}) VALUES ({placeholders})"

        cursor = self.connection.cursor()
        cursor.execute(sql, tuple(vars(model).values()))
        self.connection.commit()
        row_id = cursor.lastrowid
        rv = self.select(model=model.__class__, id=row_id)[
            0
        ]  # Retrieve the inserted row
        # self.connection.close()
        return rv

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
            # logging.info("field, field_type")
            # logging.info(field)
            # logging.info(field_type)
            # logging.info(f"model.__annotations__ == {model.__annotations__}")


            sql_type = self.get_sql_type(field_type)
            if field == "id":  # Handle the primary key case
                sql_type = f"INTEGER PRIMARY KEY AUTOINCREMENT"
                # logging.info(f"field: {field}, sql_type: {sql_type}")
            columns.append(f"{field} {sql_type}")

        columns_str = ", ".join(columns)
        sql = f"CREATE TABLE IF NOT EXISTS {model.__tablename__} ({columns_str})"
        # print(sql)
        cursor = self.connection.cursor()  # Get the cursor

        cursor.execute(sql)  # Execute the SQL
        self.connection.commit()  # Commit the transaction
        cursor.execute(f"PRAGMA table_info({model.__tablename__})")
        for row in cursor.fetchall():
            print(dict(row))
        # print(cursor.fetchall())
        cursor.close()  # Close the cursor manually

    @staticmethod
    def get_sql_type(python_type: Type) -> str:
        """Converts a Python type to an SQL type."""
        mapping = {
            Optional[PrimaryKey]: "INTEGER PRIMARY KEY AUTOINCREMENT",
            int: "INTEGER",
            str: "TEXT",
            float: "REAL",
            bool: "BOOLEAN",
            dict: "TEXT",  # SQLite lacks a JSON type natively
        }
        return mapping.get(python_type, "TEXT")

    def check_tables(self):
        """Checks and prints out the names of all tables in the SQLite database (excluding system tables)."""
        cursor = self.connection.cursor()
        cursor.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name != 'sqlite_sequence';"
        )
        tables = cursor.fetchall()
        print("Tables in the database:")
        for table in tables:
            print(table[0])
        cursor.close()

    def get_atribs_info(self,model):
        """Prints out the names and types of all columns in the table."""
        cursor = self.connection.cursor()
        cursor.execute(f"PRAGMA table_info({model.__tablename__})")
        columns = cursor.fetchall()
        print(f"Columns in the table:{model.__tablename__}")
        for column in columns:
            print(column[1], column[2])
        cursor.close()

