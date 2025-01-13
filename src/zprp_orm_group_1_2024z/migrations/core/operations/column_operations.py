from dataclasses import dataclass
import enum

from zprp_orm_group_1_2024z.migrations.core.operations.operation import Operation
from zprp_orm_group_1_2024z.migrations.core.operations.utils import get_field_info_migration_string
from zprp_orm_group_1_2024z.models.Field import FieldInfo


class OperationType(enum.Enum):
    CREATE = "CREATE"
    DELETE = "DELETE"
    ALTER = "ALTER"


@dataclass(frozen=True)
class ColumnOperation(Operation):
    """Base class for all column operations"""

    column_name: str
    field_info: FieldInfo

    def get_related_foreign_keys(self, field_info: FieldInfo) -> list[str]:
        foreign_keys = []

        if field_info.foreign_key:
            table_name, column_name = field_info.foreign_key.split(".")
            on_delete = field_info.ondelete if field_info.ondelete else "CASCADE"

            foreign_keys.append(f"FOREIGN KEY ({field_info.field_name}) REFERENCES {table_name} ({column_name}) ON DELETE {on_delete}")

        return foreign_keys

    def stringify_to_migration(self) -> str:
        pass


@dataclass(frozen=True)
class AddColumnOperation(ColumnOperation):
    """Class for adding a column"""

    operation_type: OperationType = OperationType.CREATE

    def stringify_to_migration(self):
        field_info_string: str = get_field_info_migration_string(self.field_info.field_name, self.field_info)
        return f"""AddColumnOperation(table_name="{self.table_name}", column_name="{self.column_name}",
    field_info={field_info_string})"""

@dataclass(frozen=True)
class DeleteColumnOperation(ColumnOperation):
    """Class for deleting a column"""

    operation_type: OperationType = OperationType.DELETE

    def stringify_to_migration(self):
        field_info_string: str = get_field_info_migration_string(self.field_info.field_name, self.field_info)
        return f"""DeleteColumnOperation(table_name="{self.table_name}", column_name="{self.column_name}",
    field_info={field_info_string})"""


@dataclass(frozen=True)
class AlterColumnOperation(ColumnOperation):
    """Class for deleting a column"""

    operation_type: OperationType = OperationType.ALTER

    def stringify_to_migration(self):
        field_info_string: str = get_field_info_migration_string(self.field_info.field_name, self.field_info)
        return f"""AlterColumnOperation(table_name="{self.table_name}", column_name="{self.column_name}",
    field_info={field_info_string})"""
