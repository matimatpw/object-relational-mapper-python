from dataclasses import dataclass
import enum

from zprp_orm_group_1_2024z.migrations.core.operations.operation import Operation
from zprp_orm_group_1_2024z.migrations.core.operations.utils import (
    get_field_info_migration_string,
)
from zprp_orm_group_1_2024z.models.Field import FieldInfo
import logging

class OperationType(enum.Enum):
    CREATE = "CREATE"
    DELETE = "DELETE"
    ALTER = "ALTER"


@dataclass(frozen=True)
class ColumnOperation(Operation):
    """Base class for all column operations"""

    column_name: str
    field_info: FieldInfo

    def stringify_to_migration(self) -> str:
        pass


@dataclass(frozen=True)
class AddColumnOperation(ColumnOperation):
    """Class for adding a column"""

    operation_type: OperationType = OperationType.CREATE

    def stringify_to_migration(self):
        return f"""AddColumnOperation(table_name="{self.table_name}", \tcolumn_name="{self.column_name}",
                \tfield_info={get_field_info_migration_string(self.field_info.field_name, self.field_info)})"""


@dataclass(frozen=True)
class DeleteColumnOperation(ColumnOperation):
    """Class for deleting a column"""

    operation_type: OperationType = OperationType.DELETE

    def stringify_to_migration(self):
        return f"""DeleteColumnOperation(table_name="{self.table_name}", column_name="{self.column_name}",
                field_info={get_field_info_migration_string(self.field_info.field_name, self.field_info)})"""


@dataclass(frozen=True)
class AlterColumnOperation(ColumnOperation):
    """Class for altering a column"""

    operation_type: OperationType = OperationType.ALTER

    def stringify_to_migration(self):
        return f"""AlterColumnOperation(table_name="{self.table_name}", column_name="{self.column_name}",
                field_info={get_field_info_migration_string(self.field_info.field_name, self.field_info)})"""
