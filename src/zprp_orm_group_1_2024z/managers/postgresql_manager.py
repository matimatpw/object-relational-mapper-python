import psycopg2
from typing import List, Type, Dict, Any, Optional, TypeVar, Generic
from zprp_orm_group_1_2024z.managers.i_base_manager import BaseManagerInterface
from zprp_orm_group_1_2024z.models.BaseModel import BaseModel

T = TypeVar("T", bound=BaseModel)

class PostgreSQLManager(Generic[T], BaseManagerInterface):
    connection = None

    def __init__(self):
        pass

    @classmethod
    def set_connection(cls, database_settings: dict):
        if cls.connection is None:
            cls.connection = psycopg2.connect(
                host=database_settings['host'],
                port=database_settings['port'],
                database=database_settings['database'],
                user=database_settings['user'],
                password=database_settings['password']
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

        # Add conditions to the WHERE clause
        if conditions:
            condition_string = " AND ".join([f"{k} = %s" for k in conditions.keys()])
            sql += f" WHERE {condition_string}"

        with self.connection.cursor() as cursor:
            cursor.execute(sql, tuple(conditions.values()))
            rows = cursor.fetchall()

        # Map rows to model instances
        result = []
        for row in rows:
            result.append(model(*row))

        return result

    def insert(self, model) -> T:
        columns = ", ".join(vars(model).keys())
        placeholders = ", ".join(["%s"] * len(vars(model)))
        sql = f"INSERT INTO {model.__tablename__} ({columns}) VALUES ({placeholders}) RETURNING *"

        with self.connection.cursor() as cursor:
            cursor.execute(sql, tuple(vars(model).values()))
            row = cursor.fetchone()
            self.connection.commit()

        return model.__class__(*row)

    def update(self, obj_id: Any, **data) -> Optional[T]:
        set_clause = ", ".join([f"{k} = %s" for k in data.keys()])
        sql = f"UPDATE {self.model.__tablename__} SET {set_clause} WHERE id = %s RETURNING *"

        with self.connection.cursor() as cursor:
            cursor.execute(sql, tuple(data.values()) + (obj_id,))
            row = cursor.fetchone()
            self.connection.commit()

        return self.model(**row) if row else None

    def delete_all(self, model) -> bool:
        sql = f"DELETE FROM {model.__tablename__}"

        with self.connection.cursor() as cursor:
            cursor.execute(sql)
            self.connection.commit()
            return cursor.rowcount > 0

    def delete_one(self, model, obj_id: Any) -> bool:
        sql = f"DELETE FROM {model.__tablename__} WHERE id = %s"

        with self.connection.cursor() as cursor:
            cursor.execute(sql, (obj_id,))
            self.connection.commit()
            return cursor.rowcount > 0

    def create_table(self, model):
        """Creates the table for the given model."""
        columns = []
        for field, field_type in model.__annotations__.items():
            sql_type = self.get_sql_type(field_type)
            if field == "id":  # Handle the primary key case
                sql_type = "SERIAL PRIMARY KEY"
            columns.append(f"{field} {sql_type}")

        columns_str = ", ".join(columns)
        sql = f"CREATE TABLE IF NOT EXISTS {model.__tablename__} ({columns_str})"

        with self.connection.cursor() as cursor:
            cursor.execute(sql)
            self.connection.commit()

    def check_tables(self):
        """Checks and prints out the names of all tables in the PostgreSQL database."""
        with self.connection.cursor() as cursor:
            cursor.execute(
                "SELECT table_name FROM information_schema.tables WHERE table_schema='public';"
            )
            tables = cursor.fetchall()
            print("Tables in the database:")
            for table in tables:
                print(table[0])

    def clear(self, models: list[BaseModel]):
        with self.connection.cursor() as cursor:
            for model in models:
                cursor.execute(f"DROP TABLE {model.__tablename__};")
            self.connection.commit()

    @staticmethod
    def get_sql_type(python_type: Type) -> str:
        """Converts a Python type to an SQL type."""
        mapping = {
            int: "INTEGER",
            str: "TEXT",
            float: "REAL",
            bool: "BOOLEAN",
            dict: "JSON",
        }
        return mapping.get(python_type, "TEXT")