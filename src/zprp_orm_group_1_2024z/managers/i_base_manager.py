from abc import ABC, abstractmethod
from typing import List, Type, Any, Optional, TypeVar
from pydantic import BaseModel as PydanticBaseModel
from pydantic.main import BaseModel

from zprp_orm_group_1_2024z.managers.manager_type import ManagerType

T = TypeVar("T", bound=PydanticBaseModel)

class BaseManagerInterface(ABC):
    manager_type: ManagerType = None

    @property
    @abstractmethod
    def connection(self):
        """
        Connection property
        """
        pass

    @abstractmethod
    def select(self, *fields: str, **conditions) -> List[BaseModel]:
        """
        Fetch data from the database based on the given fields and conditions
        """
        pass

    @abstractmethod
    def insert(self, model: Type[T]) -> BaseModel:
        """
        Insert a new record into the database
        """
        pass

    @abstractmethod
    def update(self, obj_id: Any, **data) -> Optional[BaseModel]:
        """
        Update a recrod in the databases by its ID
        """
        pass

    @abstractmethod
    def delete_all(self) -> bool:
        """
        Delete all records in the table.
        """
        pass

    @abstractmethod
    def delete_one(self, obj_id: Any) -> bool:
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
    def check_tables(self):
        """
        Checks and prints out the names of all tables in the PostgreSQL database.
        """
        pass

    @abstractmethod
    def clear(self, models: list[BaseModel]):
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