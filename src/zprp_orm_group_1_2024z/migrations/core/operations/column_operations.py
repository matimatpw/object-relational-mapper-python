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
from zprp_orm_group_1_2024z.migrations.core.operations.operation import Operation
from zprp_orm_group_1_2024z.models.Field import FieldInfo


class OperationType(enum.Enum):
    CREATE = "CREATE"
    DELETE = "DELETE"
    ALTER = "ALTER"


@dataclass(frozen=True)
class ColumnOperation(Operation):
    """Base class for all column operations"""

    column_name: str

    def get_related_foreign_keys(self, field_info: FieldInfo) -> list[ForeignKeyConstraint]:
        """Returns the foreign keys that are related to the column operation."""
        model_class = field_info.model if hasattr(self, 'field_info') else None
        if model_class is None:
            raise AttributeError("The field_info.model attribute is missing or not set.")

        return [c for c in model_class.relationship_fields()]

    def stringify_to_migration(self) -> str:
        pass


@dataclass(frozen=True)
class AddColumnOperation(ColumnOperation):
    """Class for adding a column"""

    field_info: FieldInfo
    operation_type: OperationType = OperationType.CREATE

    def stringify_to_migration(self):
        field_info = self.field_info
        annotation_string: str = f"annotation={field_info.annotation.__name__}" if field_info.annotation else None
        nullable_string: str = f"nullable={field_info.nullable}" if field_info.nullable else None
        primary_key_string: str = f"primary_key={field_info.primary_key}" if field_info.primary_key else None

        combined_field_info_string = ", ".join(s for s in [annotation_string, nullable_string, primary_key_string] if s is not None)
        return f"""AddColumnOperation(table_name="{self.table_name}", column_name="{self.column_name}",
    field_info=FieldInfo({combined_field_info_string}))"""

@dataclass(frozen=True)
class DeleteColumnOperation(ColumnOperation):
    """Class for deleting a column"""

    operation_type: OperationType = OperationType.DELETE

    def stringify_to_migration(self):
        return f"""DeleteColumnOperation(table_name="{self.table_name}", column_name="{self.column_name}")"""


@dataclass(frozen=True)
class AlterColumnOperation(ColumnOperation):
    """Class for deleting a column"""

    field_info: FieldInfo

    operation_type: OperationType = OperationType.ALTER

    def stringify_to_migration(self):
        field_info = self.field_info
        annotation_string: str = f"annotation={field_info.annotation.__name__}" if field_info.annotation else None
        nullable_string: str = f"nullable={field_info.nullable}" if field_info.nullable else None
        primary_key_string: str = f"primary_key={field_info.primary_key}" if field_info.primary_key else None

        combined_field_info_string = ", ".join(s for s in [annotation_string, nullable_string, primary_key_string] if s is not None)
        return f"""AlterColumnOperation(table_name="{self.table_name}", column_name="{self.column_name}",
    field_info=FieldInfo({combined_field_info_string}))"""
