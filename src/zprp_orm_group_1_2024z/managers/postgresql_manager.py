from datetime import datetime
import psycopg2
from typing import List, Type, Dict, Any, Optional, TypeVar, Generic, get_origin, Union
from zprp_orm_group_1_2024z.crud.select import Select
from zprp_orm_group_1_2024z.managers.i_base_manager import BaseManagerInterface
from zprp_orm_group_1_2024z.managers.manager_type import ManagerType
from zprp_orm_group_1_2024z.managers.utils import (
    convert_database_schema_to_field_info,
    get_column_decorators,
    get_model_primary_key,
)
from zprp_orm_group_1_2024z.models.BaseModel import BaseModel
import logging
from zprp_orm_group_1_2024z.migrations.core.generators.interfaces import Translator
from zprp_orm_group_1_2024z.migrations.core.generators.postgres.generator import PostgresGenerator
from zprp_orm_group_1_2024z.models.Field import FieldInfo

T = TypeVar("T", bound=BaseModel)


class PostgreSQLManager(Generic[T], BaseManagerInterface):
    connection = None
    manager_type = ManagerType.POSTGRESQL

    generator = PostgresGenerator()

    def __init__(self):
        pass

    @classmethod
    def set_connection(cls, database_settings: dict):
        if cls.connection is None:
            cls.connection = psycopg2.connect(
                host=database_settings["host"],
                port=database_settings["port"],
                database=database_settings["database"],
                user=database_settings["user"],
                password=database_settings["password"],
            )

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

    def insert(self, model) -> T:
        columns = []
        placeholders = []
        values = []
        for field_name, field_info in model.db_fields().items():
            value = getattr(model, field_name)
            if field_info.primary_key and not value:
                continue
            columns.append(field_name)
            placeholders.append("%s")
            values.append(value)

        columns_str = ", ".join(columns)
        placeholders_str = ", ".join(placeholders)
        sql = f"INSERT INTO {model.__tablename__} ({columns_str}) VALUES ({placeholders_str}) RETURNING *"

        with self.connection.cursor() as cursor:
            cursor.execute(sql, tuple(values))
            row = cursor.fetchone()
            self.connection.commit()

        return model.__class__(*row)

    def update(self, model: T, obj_id: int = None) -> Optional[T]:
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

        sql = f"UPDATE {model.__tablename__} SET {set_clause} WHERE {primary_key_field} = %s RETURNING *;"

        params = tuple(data.values()) + (obj_id,)

        with self.connection.cursor() as cursor:
            cursor.execute(sql, params)
            row = cursor.fetchone()
            self.connection.commit()

        return model.__class__(*row) if row else None

    def delete_all(self, model) -> bool:
        sql = f"DELETE FROM {model.__tablename__}"

        with self.connection.cursor() as cursor:
            cursor.execute(sql)
            self.connection.commit()
            return cursor.rowcount > 0

    def delete_one(self, model_or_instance: BaseModel, obj_id: int = None, obj_field = None, obj_value = None) -> bool:
        if isinstance(model_or_instance, BaseModel):
            model = model_or_instance
            obj_id = model.id
        else:
            model = model_or_instance
            if obj_id is None:
                raise ValueError(
                    "Record ID must be provided when passing the model class"
                )

        sql = f"DELETE FROM {model.__tablename__} WHERE id = %s OR {obj_field} = %s"

        with self.connection.cursor() as cursor:
            cursor.execute(sql, (obj_id, obj_value,))
            self.connection.commit()
            return cursor.rowcount > 0

    def create_table(self, model):
        """Creates the table for the given model."""
        columns = []
        for field, field_info in model.db_fields().items():
            field_type = field_info.annotation
            sql_type = (
                "SERIAL"
                if field_info.primary_key
                else self.__class__.get_sql_type(field_type)
            )
            column_string = f"{field} {sql_type}"
            column_string += get_column_decorators(self.manager_type, field_info)
            columns.append(column_string)

        columns_str = ", ".join(columns)
        sql = f"CREATE TABLE IF NOT EXISTS {model.__tablename__} ({columns_str})"

        with self.connection.cursor() as cursor:
            cursor.execute(sql)
            self.connection.commit()

    def get_tables(self):
        """
        Returns names of all tables in the database.
        """
        with self.connection.cursor() as cursor:
            cursor.execute(
                "SELECT table_name FROM information_schema.tables WHERE table_schema='public';"
            )
            tables = cursor.fetchall()
            logging.info(f"Tables: {tables}")
            return [table_name[0] for table_name in tables]

    def get_tables_schemas(self):
        with self.connection.cursor() as cursor:
            tables_schemas_converted = {}
            get_schema_query = """
                SELECT
                    cols.table_name,
                    cols.column_name,
                    cols.data_type,
                    cols.is_nullable,
                    tc.constraint_type AS key_type
                FROM
                    information_schema.columns cols
                LEFT JOIN
                    information_schema.key_column_usage kcu
                    ON cols.table_schema = kcu.table_schema
                    AND cols.table_name = kcu.table_name
                    AND cols.column_name = kcu.column_name
                LEFT JOIN
                    information_schema.table_constraints tc
                    ON kcu.table_schema = tc.table_schema
                    AND kcu.table_name = tc.table_name
                    AND kcu.constraint_name = tc.constraint_name
                WHERE
                    cols.table_schema NOT IN ('pg_catalog', 'information_schema')
                    AND cols.table_name != 'migration_log'
                ORDER BY
                    cols.table_name;
            """
            cursor.execute(get_schema_query)
            columns_schemas = cursor.fetchall()
            for column_schema in columns_schemas:
                table_name, column_name, _, _, _ = column_schema
                custom_column_schema: FieldInfo = convert_database_schema_to_field_info(self, column_schema)
                if table_name not in tables_schemas_converted:
                    tables_schemas_converted[table_name] = {column_name: custom_column_schema}
                else:
                    tables_schemas_converted[table_name][column_name] = custom_column_schema

            return tables_schemas_converted

    def clear_tables(self, models):
        with self.connection.cursor() as cursor:
            for model in models:

                if any(
                    "ondelete" in field.__dict__
                    for field in model.model_fields.values()
                ):
                    cursor.execute(
                        f"DROP TABLE IF EXISTS {model.__tablename__} CASCADE;"
                    )
                else:
                    cursor.execute(f"DROP TABLE IF EXISTS {model.__tablename__}")
            self.connection.commit()

    def exec(self, statement: Union[Select, str]):
        """
        Executes given SQL statement
        """
        sql_statement = statement.statement if isinstance(statement, Select) else statement
        with self.connection.cursor() as cursor:
            cursor.execute(sql_statement)
            if((isinstance(statement, Select) or sql_statement.strip().startswith("SELECT"))):
                rows = cursor.fetchall()

                column_names = [desc[0] for desc in cursor.description]
                result = []
                for row in rows:
                    row_dict = {column_names[i]: row[i] for i in range(len(row))}
                    result.append(row_dict)
                return result

    @staticmethod
    def get_sql_type(python_type: Type) -> str:
        """Converts a Python type to an SQL type."""
        mapping = {
            int: "INTEGER",
            str: "TEXT",
            float: "REAL",
            bool: "BOOLEAN",
            dict: "JSON",
            datetime: "TIMESTAMP DEFAULT CURRENT_TIMESTAMP"
        }
        if get_origin(python_type):
            return mapping.get(python_type.__args__[0], "TEXT")
        return mapping.get(python_type, "TEXT")

    def get_python_type(self, sql_type: str) -> Type:
        """Converts sql type to Python type"""
        mapping = {
            "INTEGER": int,
            "TEXT": str,
            "REAL": float,
            "BOOLEAN": bool,
            "JSON": dict,
            "TIMESTAMP DEFAULT CURRENT_TIMESTAMP": datetime
        }
        return mapping.get(sql_type)
