from abc import ABC, abstractmethod
from dataclasses import dataclass, field
import enum
from typing import Any, Optional
from typing import TypeVar, Generic


from zprp_orm_group_1_2024z.migrations.core.operations.constraint_operation import (
    CheckConstraint,
    Constraint,
    ForeignKeyConstraint,
)
from zprp_orm_group_1_2024z.models.BaseModel import BaseModel


class UnableToReverseError(TypeError):
    """Error thrown after an attempt to reverse an irreversible database operation"""


class OperationType(enum.Enum):
    CREATE = enum.auto()
    DELETE = enum.auto()


# Define a type variable
T = TypeVar("T")


@dataclass(unsafe_hash=True)
class BaseColumn(Generic[T]):
    name: str
    data_type: T
    column_constraints: list[Constraint] = field(default_factory=list, hash=False)


@dataclass(frozen=True)
class ColumnOperation(ABC):
    """Base class for all column operations"""

    is_reversible: bool = field(init=False)
    operation_type: OperationType = field(init=False)
    table: BaseModel
    column: BaseColumn[Any]

    def get_related_foreign_keys(self):
        """Returns the foreign keys that are related to the column operation."""
        return [c for c in self.table.__class__.relationship_fields()]

    @abstractmethod
    def reverse_operation(self) -> "ColumnOperation":
        """Generates a table operation that reverses if possible else, throws an exception"""

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(table={self.table}, is_reversible={self.is_reversible})"


@dataclass(frozen=True)
class AddColumnOperation(ColumnOperation):
    """Class for adding a column"""

    is_reversible: bool = field(init=False, default=True)
    operation_type: OperationType = field(init=False, default=OperationType.CREATE)

    # constraints in column
    related_foreign_key: Optional[ForeignKeyConstraint] = field(default=None)
    related_check: Optional[CheckConstraint] = field(default=None)

    def reverse_operation(self):
        return DeleteColumnOperation(table=self.table, column=self.column)

    def __repr__(self) -> str:
        return super().__repr__()


@dataclass(frozen=True)
class DeleteColumnOperation(ColumnOperation):
    """Class for deleting a column"""

    is_reversible: bool = field(init=False, default=False)
    operation_type: OperationType = field(init=False, default=OperationType.DELETE)

    def reverse_operation(self) -> ColumnOperation:
        raise UnableToReverseError(
            f"Reversing a {self.__class__.__name__} is not supported."
        )

    def __repr__(self) -> str:
        return super().__repr__()
