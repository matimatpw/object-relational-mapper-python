from abc import ABC, abstractmethod
from pydantic import BaseModel, Field


class InsertRow(BaseModel):
    name: str = Field(..., title="Column name")
    value: str = Field(..., title="Column value")


class BaseDataMutator(ABC):

    @abstractmethod
    def insert_row(self, table_name: str, row: list[InsertRow]):
        """
        Insert a row in the table
        """
        pass

    # @abstractmethod
    # def delete_row(self, table_name: str, row: list[InsertRow]):
    #     """
    #     Insert a row in the table
    #     """
    #     pass
