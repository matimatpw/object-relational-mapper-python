import pymysql
from typing import List, Type, Dict, Any, Optional, TypeVar, Generic
from zprp_orm_group_1_2024z.managers.i_base_manager import BaseManagerInterface
from zprp_orm_group_1_2024z.models.BaseModel import BaseModel
from zprp_orm_group_1_2024z.managers.manager_type import ManagerType
from zprp_orm_group_1_2024z.crud.select import Select
from zprp_orm_group_1_2024z.managers.utils import get_column_decorators



T = TypeVar("T", bound=BaseModel)

class MySQLManager(Generic[T], BaseManagerInterface):
    connection = None
    manager_type = ManagerType.MYSQL


    def __init__(self):
        pass

    @classmethod
    def set_connection(cls, database_settings: dict):
        """Sets up connection to the MYSQL database."""
        if not cls.connection:
            cls.connection = pymysql.connect(
                host=database_settings["host"],
                user=database_settings["user"],
                password=database_settings["password"],
                database=database_settings["db"],
                port=database_settings["port"]
            )

    def select(self, model, *fields: str, **conditions):
        """
        Select records from the MySQL database.
        Args:
            model: The model class representing the table.
            fields: Optional field names to retrieve (defaults to all fields).
            conditions: Conditions for the WHERE clause.
        Returns:
            A list of instances of the model class populated with the selected data.
        """
        fields_str = ", ".join(fields) if fields else "*"

        sql = f"SELECT {fields_str} FROM {model.__tablename__}"

        if conditions:
            condition_string = " AND ".join([f"{k} = %s" for k in conditions.keys()])
            sql += f" WHERE {condition_string}"

        with self.connection.cursor() as cursor:
            cursor.execute(sql, tuple(conditions.values()))
            rows = cursor.fetchall()

        result = []
        for row in rows:
            result.append(model(*row))

        return result

    def insert(self, model_instance):
        """Inserts the given model instance into the database."""
        columns = []
        placeholders = []
        values = []

        for field_name, field_info in model_instance.__class__.model_fields.items():
            if field_info.primary_key:
                continue

            columns.append(field_name)
            placeholders.append("%s")
            values.append(getattr(model_instance, field_name))

        columns_str = ", ".join(columns)
        placeholders_str = ", ".join(placeholders)
        sql = f"INSERT INTO {model_instance.__class__.__tablename__} ({columns_str}) VALUES ({placeholders_str})"

        with self.connection.cursor() as cursor:
            cursor.execute(sql, tuple(values))

            last_inserted_id = cursor.lastrowid

            cursor.execute(f"SELECT * FROM {model_instance.__class__.__tablename__} WHERE id = %s", (last_inserted_id,))
            row = cursor.fetchone()

        if row is None:
            raise Exception("Insert failed, no row was returned.")

        return model_instance.__class__(*row)



    def update(self, obj_id: Any, **data) -> Optional[T]:
        ...
        raise NotImplementedError


    def delete_all(self) -> bool:
        ...
        raise NotImplementedError

    def delete_one(self, obj_id: Any) -> bool:
        ...
        raise NotImplementedError

    def create_table(self, model):
        """Creates the table for the given model in MySQL."""
        columns = []
        for field, field_info in model.model_fields.items():
            field_type = field_info.annotation
            sql_type = self.get_sql_type(field_type)  # Convert Python types to MySQL types

            # If the field is a primary key, handle it accordingly
            if field_info.primary_key:
                sql_type = f"{sql_type} PRIMARY KEY"

            # Construct the column definition string
            column_string = f"{field} {sql_type}"

            # Add any other decorators (like NOT NULL, UNIQUE, etc.)
            column_string += get_column_decorators(self.manager_type, field_info)

            columns.append(column_string)

        # Join all column definitions to form the full CREATE TABLE statement
        columns_str = ", ".join(columns)
        sql = f"CREATE TABLE IF NOT EXISTS {model.__tablename__} ({columns_str})"

        # Execute the SQL query to create the table
        with self.connection.cursor() as cursor:
            cursor.execute(sql)
            self.connection.commit()


    def get_tables(self):
        """
        Returns names of all tables in the database.
        """
        ...
        raise NotImplementedError

    def clear(self, models):
        ...
        raise NotImplementedError


    def exec(self, select: Select):
        """
        Executes given SQL statement
        """
        ...
        raise NotImplementedError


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