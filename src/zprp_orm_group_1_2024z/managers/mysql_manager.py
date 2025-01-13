from typing_extensions import is_protocol
import pymysql
from typing import List, Type, Dict, Any, Optional, TypeVar, Generic, get_origin, Union

import pymysql.cursors
from zprp_orm_group_1_2024z.managers.i_base_manager import BaseManagerInterface
from zprp_orm_group_1_2024z.models.BaseModel import BaseModel
from zprp_orm_group_1_2024z.managers.manager_type import ManagerType
from zprp_orm_group_1_2024z.crud.select import Select
from zprp_orm_group_1_2024z.managers.utils import (
    get_column_decorators,
    get_model_primary_key,
)
import logging

from zprp_orm_group_1_2024z.models.Field import FieldInfo
from zprp_orm_group_1_2024z.migrations.core.generators.mysql.generator import MySQLGenerator

T = TypeVar("T", bound=BaseModel)


class MySQLManager(Generic[T], BaseManagerInterface):
    connection = None
    manager_type = ManagerType.MYSQL
    generator = MySQLGenerator()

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
                port=database_settings["port"],
                charset="utf8mb4",
                cursorclass=pymysql.cursors.DictCursor,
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
            result.append(model(**row))

        return result

    def insert(self, model_instance):
        """Inserts the given model instance into the database."""
        columns = []
        placeholders = []
        values = []

        for field_name, field_info in model_instance.__class__.db_fields().items():
            value = getattr(model_instance, field_name)
            if field_info.primary_key and not value:
                continue

            columns.append(field_name)
            placeholders.append("%s")
            values.append(value)

        columns_str = ", ".join(columns)
        placeholders_str = ", ".join(placeholders)
        sql = f"INSERT INTO {model_instance.__class__.__tablename__} ({columns_str}) VALUES ({placeholders_str})"

        with self.connection.cursor() as cursor:
            cursor.execute(sql, tuple(values))

            last_inserted_id = cursor.lastrowid

            cursor.execute(
                f"SELECT * FROM {model_instance.__class__.__tablename__} WHERE id = %s",
                (last_inserted_id,),
            )
            row = cursor.fetchone()

        if row is None:
            raise Exception("Insert failed, no row was returned.")

        return model_instance.__class__(**row)

    def update(self, model: T, obj_id: int = None) -> Optional[T]:
        """Updates a record with the given ID."""
        primary_key_field = get_model_primary_key(model)

        if not primary_key_field:
            raise ValueError("No primary key defined on the model class.")

        if not obj_id:
            obj_id = getattr(model, primary_key_field, None)
            if obj_id is None:
                raise ValueError("Primary key value is missing from the object.")

        data = {
            field: getattr(model, field)
            for field in model.db_fields()
            if field != primary_key_field
        }
        set_clause = ", ".join([f"{field} = %s" for field in data.keys()])

        sql = f"UPDATE {model.__tablename__} SET {set_clause} WHERE {primary_key_field} = %s"

        params = tuple(data.values()) + (obj_id,)

        with self.connection.cursor() as cursor:
            cursor.execute(sql, params)
            self.connection.commit()

            affected_rows = cursor.rowcount
            if affected_rows > 0:
                select_sql = f"SELECT * FROM {model.__tablename__} WHERE {primary_key_field} = %s"
                cursor.execute(select_sql, (obj_id,))
                row = cursor.fetchone()

        return model.__class__(**row) if row else None

    def delete_all(self, model) -> bool:
        """Deletes all records from the given model's table."""
        sql = f"DELETE FROM {model.__tablename__}"

        with self.connection.cursor() as cursor:
            cursor.execute(sql)
            self.connection.commit()
            return cursor.rowcount > 0

    def delete_one(self, model: BaseModel, obj_id: Any, obj_field = None, obj_value = None) -> bool:
        """Deletes a record from the given model's table by ID."""
        sql = f"DELETE FROM {model.__tablename__} WHERE id = %s"

        with self.connection.cursor() as cursor:
            cursor.execute(sql, (obj_id,))
            self.connection.commit()
            return cursor.rowcount > 0

    def create_table(self, model):
        """Creates the table for the given model in MySQL."""
        columns = []
        foreign_keys = []
        for field, field_info in model.model_fields.items():
            if not isinstance(field_info, FieldInfo):
                continue
            field_type = field_info.annotation
            sql_type = self.get_sql_type(field_type)
            if field_info.foreign_key:
                table_name, column_name = field_info.foreign_key.split(".")
                foreign_keys.append(
                    f"FOREIGN KEY ({field}) REFERENCES {table_name}({column_name})"
                )
                if field_info.ondelete:
                    foreign_keys[-1] += f" ON DELETE {field_info.ondelete.upper()}"
                # else:
                #     foreign_keys[-1] += " ON DELETE SET NULL"

            column_string = f"{field} {sql_type}"
            column_string += get_column_decorators(self.manager_type, field_info)
            columns.append(column_string)

        columns.extend(foreign_keys)

        columns_str = ", ".join(columns)
        sql = f"CREATE TABLE IF NOT EXISTS {model.__tablename__} ({columns_str})"

        logging.info(f"Creating table {model.__tablename__} with SQL: {sql}")

        with self.connection.cursor() as cursor:
            cursor.execute(sql)
            self.connection.commit()

    def get_tables(self):
        """Returns names of all tables in the database."""
        with self.connection.cursor() as cursor:
            cursor.execute(
                "SELECT table_name FROM information_schema.tables WHERE table_schema = 'database';"
            )
            tables = cursor.fetchall()
            logging.info(f"Tables: {tables}")
            return [table_name["TABLE_NAME"] for table_name in tables]

    def clear_tables(self, models):
        """Drops the tables for the given models."""
        with self.connection.cursor() as cursor:
            for model in models:
                if any(
                    "ondelete" in field.__dict__
                    for field in model.model_fields.values()
                ):
                    cursor.execute("SET FOREIGN_KEY_CHECKS = 0;")
                    cursor.execute(
                        f"DROP TABLE IF EXISTS {model.__tablename__} CASCADE;"
                    )
                    cursor.execute("SET FOREIGN_KEY_CHECKS = 1;")
                else:

                    cursor.execute(f"DROP TABLE IF EXISTS {model.__tablename__}")
            self.connection.commit()

    def exec(self, statement: Union[Select, str]):
        """
        Executes a given SQL statement.
        """
        sql_statement = statement.statement if isinstance(statement, Select) else statement
        with self.connection.cursor() as cursor:
            print(sql_statement)
            cursor.execute(sql_statement)

            if isinstance(statement, Select) or sql_statement.strip().upper().startswith("SELECT"):
                rows = cursor.fetchall()

                print("Rows fetched:", rows)
                if rows and isinstance(rows[0], dict):
                    result = rows
                else:  #
                    column_names = [desc[0] for desc in cursor.description]
                    result = [
                        {column_names[i]: row[i] for i in range(len(row))}
                        for row in rows
                    ]

                return result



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
