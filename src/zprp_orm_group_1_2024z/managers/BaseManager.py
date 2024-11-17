import psycopg2
from psycopg2.extras import RealDictCursor
from typing import List, Type, Dict, Any, Optional, TypeVar, Generic
from pydantic import BaseModel as PydanticBaseModel
from zprp_orm_group_1_2024z.models.Types import PrimaryKey
from zprp_orm_group_1_2024z.models.Field import FieldMeta

T = TypeVar('T', bound=PydanticBaseModel)

class BaseManager(Generic[T]):
    connection = None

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

    def __init__(self, model: Type[T]):
        self.model = model


    def select(self, *fields: str, **conditions) -> List[T]:
        fields_str = ', '.join(fields) if fields else '*'
        sql = f"SELECT {fields_str} FROM {self.model.__tablename__}"

        if conditions:
            condition_string = ' AND '.join([f"{k} = %s" for k in conditions.keys()])
            sql += f" WHERE {condition_string}"

        with self.connection.cursor(cursor_factory=RealDictCursor) as cursor:
            cursor.execute(sql, tuple(conditions.values()))
            rows = cursor.fetchall()
            return [self.model(**row) for row in rows]

    def insert(self, **data) -> T:
        columns = ', '.join(data.keys())
        placeholders = ', '.join(['%s'] * len(data))
        sql = f"INSERT INTO {self.model.__tablename__} ({columns}) VALUES ({placeholders}) RETURNING *"

        with self.connection.cursor(cursor_factory=RealDictCursor) as cursor:
            cursor.execute(sql, tuple(data.values()))
            self.connection.commit()
            return self.model(**cursor.fetchone())

    def update(self, obj_id: Any, **data) -> Optional[T]:
        set_clause = ', '.join([f"{k} = %s" for k in data.keys()])
        sql = f"UPDATE {self.model.__tablename__} SET {set_clause} WHERE id = %s RETURNING *"

        with self.connection.cursor(cursor_factory=RealDictCursor) as cursor:
            cursor.execute(sql, tuple(data.values()) + (obj_id,))
            self.connection.commit()
            updated_row = cursor.fetchone()
            return self.model(**updated_row) if updated_row else None

    def delete_all(self) -> bool:
        sql = f"DELETE FROM {self.model.__tablename__}"

        with self.connection.cursor() as cursor:
            cursor.execute(sql)
            self.connection.commit()
            return cursor.rowcount > 0

    def delete_one(self, obj_id: Any) -> bool:
        sql = f"DELETE FROM {self.model.__tablename__} WHERE id = %s"

        with self.connection.cursor() as cursor:
            cursor.execute(sql, (obj_id,))
            self.connection.commit()
            return cursor.rowcount > 0

    def create_table(self):
        """Creates the table for the given model."""
        columns = []
        for field, field_type in self.model.__annotations__.items():
            meta_data = getattr(self.model, field, None)
            if isinstance(meta_data, FieldMeta):
                sql_type = "SERIAL PRIMARY KEY"
            else:
                sql_type = BaseManager.get_sql_type(field_type)
                columns.append(f"{field} {sql_type}")

        columns_str = ", ".join(columns)
        
        query = f"CREATE TABLE IF NOT EXISTS {self.model.__tablename__} ({columns_str})"

        with self.connection.cursor() as cursor:
            cursor.execute(query)
            self.connection.commit()

    @staticmethod
    def get_sql_type(python_type: Type) -> str:
        """Converts a Python type to an SQL type."""
        mapping = {
            # PrimaryKey: "SERIAL PRIMARY KEY",
            str: "TEXT",
            int: "INTEGER",
            float: "REAL",
            bool: "BOOLEAN",
            dict: "JSONB",
        }
        return mapping.get(python_type, "TEXT")