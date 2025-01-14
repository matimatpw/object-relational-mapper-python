import sqlite3
from typing import Generic, Optional, TypeVar, Union
from zprp_orm_group_1_2024z.crud.select import Select
from zprp_orm_group_1_2024z.managers.i_base_manager import BaseManagerInterface
from zprp_orm_group_1_2024z.managers.sqlite.sqlite_utils import SqliteUtils
from zprp_orm_group_1_2024z.migrations.core.generators.sqlite3.generator import (
    SQLiteGenerator,
)
from zprp_orm_group_1_2024z.models.BaseModel import BaseModel
from zprp_orm_group_1_2024z.managers.utils import (
    get_column_decorators,
    get_model_primary_key,
)
from zprp_orm_group_1_2024z.managers.manager_type import ManagerType
from zprp_orm_group_1_2024z.models.Field import FieldInfo, RelationshipInfo
from zprp_orm_group_1_2024z.migrations.core.generators.sqlite3.generator import (
    SQLiteGenerator,
)
from zprp_orm_group_1_2024z.models.Field import FieldInfo
from typing import TypeVar, Generic, Union


T = TypeVar("T", bound=BaseModel)


class SQLiteManager(Generic[T], BaseManagerInterface):
    connection = None
    manager_type = ManagerType.SQLITE
    generator = SQLiteGenerator()
    utils = SqliteUtils()

    def __init__(self):
        pass

    @classmethod
    def set_connection(cls, database_settings: dict):
        """Sets up the connection to the SQLite database."""
        database_path = database_settings["path"]
        if cls.connection is None:
            cls.connection = sqlite3.connect(database_path)
            cls.connection.row_factory = sqlite3.Row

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
            condition_string = " AND ".join([f"{k} = ?" for k in conditions.keys()])
            sql += f" WHERE {condition_string}"

        cursor = self.connection.cursor()
        cursor.execute(sql, tuple(conditions.values()))
        rows = cursor.fetchall()
        cursor.close()

        result = []
        for row in rows:
            result.append(model(*row))

        return result

    def insert(self, model: T) -> T:

        columns = ", ".join(model.db_fields().keys())
        placeholders = ", ".join(["?"] * len(dict(model)))
        sql = f"INSERT INTO {model.__tablename__} ({columns}) VALUES ({placeholders})"

        cursor = self.connection.cursor()
        cursor.execute(sql, tuple(dict(model).values()))
        self.connection.commit()

        last_inserted_id = cursor.lastrowid

        cursor.execute(
            f"SELECT * FROM {model.__class__.__tablename__} WHERE id = ?",
            (last_inserted_id,),
        )
        row = cursor.fetchone()

        return model.__class__(*row)

    def update(self, model: T, obj_id: int = None) -> Optional[T]:
        """Update the fields of the given object in the database."""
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
        set_clause = ", ".join([f"{field} = ?" for field in data.keys()])

        sql = f"UPDATE {model.__tablename__} SET {set_clause} WHERE {primary_key_field} = ?"

        params = tuple(data.values()) + (obj_id,)

        cursor = self.connection.cursor()
        cursor.execute(sql, params)
        rv = self.select(model=model.__class__, id=obj_id)[0]
        self.connection.commit()

        return rv if cursor.rowcount > 0 else None

    def delete_all(self, model: BaseModel) -> bool:
        sql = f"DELETE FROM {model.__tablename__}"

        cursor = self.connection.cursor()
        cursor.execute(sql)
        self.connection.commit()
        return cursor.rowcount > 0

    def delete_one(
        self,
        model_or_instance: BaseModel,
        obj_id: int = None,
        obj_field=None,
        obj_value=None,
    ) -> bool:
        primary_key_field = get_model_primary_key(model_or_instance)
        if isinstance(model_or_instance, BaseModel):
            model = model_or_instance
            obj_id = model[primary_key_field]
        else:
            model = model_or_instance
            if obj_id is None:
                raise ValueError(
                    "Record ID must be provided when passing the model class"
                )

        sql = f"DELETE FROM {model.__tablename__} WHERE {primary_key_field} = ?"

        cursor = self.connection.cursor()
        cursor.execute(sql, (obj_id,))
        self.connection.commit()
        return cursor.rowcount > 0

    def create_table(self, model: BaseModel):
        """Creates the table for the given model."""
        columns = []
        for field, field_info in model.db_fields().items():
            if not isinstance(field_info, FieldInfo):
                continue
            field_type = field_info.annotation
            sql_type = self.utils.__class__.get_sql_type(field_type)
            column_string = f"{field} {sql_type}"
            column_string += get_column_decorators(self.manager_type, field_info)
            columns.append(column_string)

        columns_str = ", ".join(columns)
        sql = f"CREATE TABLE IF NOT EXISTS {model.__tablename__} ({columns_str})"

        cursor = self.connection.cursor()
        cursor.execute(sql)
        self.connection.commit()
        cursor.close()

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

    # def exec(self, statement: Union[Select, str]):
    #     """
    #     Executes given SQL statement
    #     Executes a given SQL statement and returns results if it is a SELECT statement.
    #     """
    #     sql_statement = (
    #         statement.statement if isinstance(statement, Select) else statement
    #     )
    #
    #     cursor = self.connection.cursor()
    #     try:
    #         print(sql_statement)
    #         cursor.execute(sql_statement)
    #
    #         if isinstance(
    #             statement, Select
    #         ) or sql_statement.strip().upper().startswith("SELECT"):
    #             rows = cursor.fetchall()
    #             column_names = [desc[0] for desc in cursor.description]
    #
    #             result = [
    #                 {column_names[i]: row[i] for i in range(len(row))} for row in rows
    #             ]
    #             return result
    #     finally:
    #         cursor.close()

    def exec(self, statement: Union[Select, str]):
        """
        Executes given SQL statement
        """
        sql_statement = (
            statement.statement if isinstance(statement, Select) else statement
        )
        cursor = self.connection.cursor()

        # For SELECT/PRAGMA queries, fetch the results
        cursor.execute(sql_statement)
        if sql_statement.strip().startswith(
            "SELECT"
        ) or sql_statement.strip().startswith("PRAGMA"):
            rows = cursor.fetchall()

            column_names = [desc[0] for desc in cursor.description]
            result = []
            for row in rows:
                row_dict = {column_names[i]: row[i] for i in range(len(row))}
                result.append(row_dict)
            return result
        else:
            # If it's not SELECT, return the result of execute
            self.connection.commit()
            return None
