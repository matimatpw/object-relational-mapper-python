from abc import ABC, abstractmethod
from typing import Any

from zprp_orm_group_1_2024z.adapters.base_adapter import BaseColumn, BaseTable


class BaseInspector(ABC):

    @abstractmethod
    def get_tables(self) -> list[BaseTable[BaseColumn[Any]]]:
        """
        Get all tables from database
        """
        pass

    @abstractmethod
    def get_tables_names(self) -> list[str]:
        """
        Get all tables names from database
        """
        pass

    @abstractmethod
    def get_table_columns(self, table_name: str) -> list[BaseColumn[Any]]:
        """
        Get all columns from a table
        """
        pass
