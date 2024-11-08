from abc import ABC, abstractmethod
from dataclasses import dataclass, field


# NOTE: im not using @total_ordering now, maybe i should i dont see the point rn
@dataclass(unsafe_hash=False)
class BaseColumn[T]:
    name: str
    data_type: T
    column_constraints: list[T] = field(default_factory=list, hash=False)

    def __str__(self) -> str:
        return f"{self.name} {self.data_type}"


@dataclass(unsafe_hash=False)
class BaseTable[T]:
    name: str
    columns: list[T] = field(default_factory=list)
    table_constraints: set[T] = field(default_factory=set, hash=False)

    def __str__(self) -> str:
        return self.name


class BaseAdapter(ABC):
    """
    Base adapter class that has to be properly implemented by the database specific adapter class.
    """

    # NOTE: This should accept some kind of table Object, working on it...
    @abstractmethod
    def create_table(self, table):
        """Create a table in the database"""
        pass

    @abstractmethod
    def execute_migration(self, preview: bool = False):
        """
        Execute the migration
        ---
        Parameters:
        preview : bool, optional
            If true, it should display the SQL preview string
        """
        pass
