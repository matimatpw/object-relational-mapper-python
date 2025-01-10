from abc import ABC, abstractmethod
from typing import List, Type, Optional, TypeVar, Union
from pydantic import BaseModel as PydanticBaseModel
from zprp_orm_group_1_2024z.managers.manager_type import ManagerType
from zprp_orm_group_1_2024z.migrations.core.generators.interfaces import Translator

T = TypeVar("T", bound=PydanticBaseModel)


class BaseManagerInterface(ABC):
    manager_type: ManagerType = None
    generator: Translator = None

    @classmethod
    @abstractmethod
    def set_connection(cls, database_settings: dict):
        """
        Set the connection to the database, you should pass dict with values that your adaper uses
        example: SQLite: {"path": ":memory:"}
        """
        pass

    @abstractmethod
    def select(self, *fields: str, **conditions) -> List[T]:
        """
        Fetch data from the database based on the given fields and conditions
        """
        pass

    @abstractmethod
    def insert(self, model: Type[T]) -> T:
        """
        Insert a new record into the database
        """
        pass

    @abstractmethod
    def update(self, model: T, obj_id: int = None) -> Optional[T]:
        """
        Update a recrod in the databases by its ID
        """
        pass

    @abstractmethod
    def delete_all(self, model: Type[T]) -> bool:
        """
        Delete all records in the table.
        """
        pass

    @abstractmethod
    def delete_one(self, model_instance: Union[T, Type[T]], obj_id: int = None, obj_field = None, obj_value = None) -> bool:
        """
        Delete a single record by its ID.
        """
        pass

    @abstractmethod
    def create_table(self, model: Type[T]):
        """
        Create a table for the model in the database.
        """
        pass

    @abstractmethod
    def get_tables(self):
        """
        Returns names of all tables in the database.
        """
        pass

    @abstractmethod
    def get_tables_schemas(self):
        """
        Returns schemas of all tables in the database.
        """
        pass

    @abstractmethod
    def clear_tables(self, models):
        """
        Deletes schemas and data for given models in database.
        """
        pass

    @abstractmethod
    def exec(self, select):
        """
        Executes given SQL statement
        """
        pass

    @staticmethod
    @abstractmethod
    def get_sql_type(python_type: Type) -> str:
        """Convert a Python type to an SQL type."""
        pass

    @abstractmethod
    def get_python_type(sql_type: str) -> Type:
        """Converts sql type to Python type"""
        pass
