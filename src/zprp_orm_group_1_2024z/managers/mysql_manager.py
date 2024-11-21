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
        #     pymysql.connect(
        # host='localhost',
        # user='root',
        # password = "pass",
        # db='College',
        # )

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
        ...

    def insert(self, model) -> T:
        ...

    def update(self, obj_id: Any, **data) -> Optional[T]:
        ...
    def delete_all(self) -> bool:
        ...
    def delete_one(self, obj_id: Any) -> bool:
        ...

    def create_table(self, model: BaseModel):
        """Creates the table for the given model."""
        ...

    def get_tables(self):
        """
        Returns names of all tables in the database.
        """
        ...

    def clear(self, models):
        ...

    def exec(self, select: Select):
        """
        Executes given SQL statement
        """
        ...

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