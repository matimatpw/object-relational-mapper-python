import sqlite3
from typing import Any, Generic, Optional, Type, TypeVar
from zprp_orm_group_1_2024z.crud.select import Select
from zprp_orm_group_1_2024z.managers.i_base_manager import BaseManagerInterface
from zprp_orm_group_1_2024z.models.BaseModel import BaseModel
from zprp_orm_group_1_2024z.managers.utils import get_column_decorators
from zprp_orm_group_1_2024z.managers.manager_type import ManagerType

T = TypeVar("T", bound=BaseModel)


class SQLiteManager(Generic[T], BaseManagerInterface):
    connection = None
    manager_type = ManagerType.SQLITE

    def __init__(self):
        pass

    @classmethod
    def set_connection(cls, database_settings: dict):
        """Sets up the connection to the SQLite database."""
        database_path = database_settings["path"]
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
            result.append(model(*row))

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

    def update(self, model: T) -> Optional[T]:
        """Update the fields of the given object in the database."""
        table_name = model.__class__.__tablename__

        primary_key_field = None
        for field_name, field_info in model.model_fields.items():
            if getattr(field_info, "primary_key", False):
                primary_key_field = field_name
                break

        if not primary_key_field:
            raise ValueError("No primary key defined on the model class.")

        primary_key_value = getattr(model, primary_key_field, None)
        if primary_key_value is None:
            raise ValueError("Primary key value is missing from the object.")

        data = {
            field: getattr(model, field)
            for field in model.model_fields
            if field != primary_key_field
        }
        set_clause = ", ".join([f"{field} = ?" for field in data.keys()])

        sql = f"UPDATE {table_name} SET {set_clause} WHERE {primary_key_field} = ?"

        params = tuple(data.values()) + (primary_key_value,)

        cursor = self.connection.cursor()
        cursor.execute(sql, params)
        self.connection.commit()

        return model if cursor.rowcount > 0 else None

    def delete_all(self) -> bool:
        sql = f"DELETE FROM {self.model.__tablename__}"

        with self.connection.cursor() as cursor:
            cursor.execute(sql)
            self.connection.commit()
            return cursor.rowcount > 0

    def delete_one(self, model_or_instance: BaseModel, obj_id: int = None) -> bool:
        if isinstance(model_or_instance, BaseModel):
            model = model_or_instance
            obj_id = model.id
        else:
            model = model_or_instance
            if obj_id is None:
                raise ValueError("Record ID must be provided when passing the model class")

        sql = f"DELETE FROM {model.__tablename__} WHERE id = ?"

        cursor = self.connection.cursor()
        cursor.execute(sql, (obj_id,))
        self.connection.commit()
        return cursor.rowcount > 0

    def create_table(self, model: BaseModel):
        """Creates the table for the given model."""
        columns = []
        for field, field_info in model.model_fields.items():
            field_type = field_info.annotation
            sql_type = self.__class__.get_sql_type(field_type)
            column_string = f"{field} {sql_type}"
            column_string += get_column_decorators(self.manager_type, field_info)
            columns.append(column_string)

        columns_str = ", ".join(columns)
        sql = f"CREATE TABLE IF NOT EXISTS {model.__tablename__} ({columns_str})"

        cursor = self.connection.cursor()  # Get the cursor
        cursor.execute(sql)  # Execute the SQL
        self.connection.commit()  # Commit the transaction
        cursor.close()  # Close the cursor manually

    def get_tables(self):
        """
        Returns names of all tables in the database.
        """
        cursor = self.connection.cursor()
        cursor.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name != 'sqlite_sequence';"
        )
        tables = cursor.fetchall()
        return [table_name[0] for table_name in tables]

    def clear_tables(self, models):
        cursor = self.connection.cursor()
        for model in models:
            cursor.execute(f"DROP TABLE IF EXISTS {model.__tablename__};")

    def exec(self, select: Select):
        """
        Executes given SQL statement
        """
        cursor = self.connection.cursor()
        rows = cursor.execute(select.statement).fetchall()
        result = []
        for row in rows:
            result.append(select.model(*row))

        return result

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
        return mapping.get(python_type, "TEXT")
