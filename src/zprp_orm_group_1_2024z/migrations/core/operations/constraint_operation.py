from abc import ABC
from dataclasses import dataclass, field
import enum
from typing import Any
from functools import total_ordering

from zprp_orm_group_1_2024z.migrations.core.operations.operation import Operation


class ConstraintType(enum.Enum):
    NOT_NULL = "NOT NULL"
    UNIQUE = "UNIQUE"
    PRIMARY_KEY = "PRIMARY KEY"
    FOREIGN_KEY = "FOREIGN KEY"
    CHECK = "CHECK"
    DEFAULT = "DEFAULT"
#on delete jeszcze chyba czy nie @guys? TODO

@dataclass(frozen=True)
class Constraint(Operation):
    """Base class for all constraints"""

    constraint_type: ConstraintType = field(init=False)

    def __repr__(self):
        return f"{self.__class__.__name__}('{self.constraint_type.value}', '{self.table_name}')"


@total_ordering
@dataclass(frozen=True)
class ColumnWideConstraint(Constraint):
    """Base class for constraints that apply to a column instead of multiple (e.g. composite foreign keys)"""

    column_name: str

    def __repr__(self):
        return f"{self.__class__.__name__}('{self.constraint_type.value}', '{self.column_name}')"

    # TODO: i guess we dont need that
    def __lt__(self, other: Any):
        if isinstance(other, ColumnWideConstraint):
            return (self.column_name + self.__class__.__name__ + str(self.__dict__)) < (
                other.column_name + other.__class__.__name__ + str(other.__dict__)
            )
        return NotImplemented


@dataclass(frozen=True, repr=False)
class TableWideConstraint(Constraint):
    """Base class for constraints that apply to a table - foreign keys and check constraints"""


@dataclass(frozen=True, repr=False)
class NotNullConstraint(ColumnWideConstraint):
    """Class for the NOT NULL constraint"""

    constraint_type: ConstraintType = field(init=False, default=ConstraintType.NOT_NULL)


@dataclass(frozen=True, repr=False)
class UniqueConstraint(ColumnWideConstraint):
    """Class for the UNIQUE constraint"""

    constraint_type: ConstraintType = field(init=False, default=ConstraintType.UNIQUE)


@dataclass(frozen=True, repr=False)
class PrimaryKeyConstraint(ColumnWideConstraint):
    """Class for the PRIMARY KEY constraint"""

    constraint_type: ConstraintType = field(
        init=False, default=ConstraintType.PRIMARY_KEY
    )


@dataclass(frozen=True, unsafe_hash=True, repr=False)
class ForeignKeyConstraint(TableWideConstraint):
    """Class for the FOREIGN KEY constraint"""

    constraint_type: ConstraintType = field(
        init=False, default=ConstraintType.FOREIGN_KEY
    )
    referenced_table: str
    # should map the corresponding column names, e.g. {referecing_col: referenced_col, ...}
    column_mapping: dict[str, str] = field(hash=False)

    def __repr__(self):
        return f"{self.__class__.__name__}('{self.constraint_type.value}', '{self.table_name}', '{self.referenced_table}', {self.column_mapping})"


@dataclass(frozen=True, repr=False)
class CheckConstraint(TableWideConstraint):
    """Class for the CHECK constraint"""

    constraint_type: ConstraintType = field(init=False, default=ConstraintType.CHECK)
    condition: str

    def __repr__(self):
        return f"{self.__class__.__name__}('{self.constraint_type.value}', '{self.condition}')"
