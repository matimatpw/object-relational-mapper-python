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
        return f"""AddColumnOperation(table_name="{self.table_name}", column_name="{self.column_name}",
                field_info={get_field_info_migration_string(self.field_info.field_name, self.field_info)})"""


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


    def get_related_foreign_keys(self, field_info:FieldInfo, col_name: str) -> list[str]:
        """
        Generate SQL for related foreign key constraints based on field information.

        Args:
            field_info (FieldInfo): The field information containing metadata about the field.

        Returns:
            List[str]: A list of SQL fragments for foreign key constraints.
        """
        constraints = []

        if field_info.foreign_key and field_info.foreign_key != "False":
            print(f"FOREIGN KEY: {field_info.foreign_key}")
            print(f"fk_type: {type(field_info.foreign_key)}")
            referenced_table_name, referenced_column_name = (
                field_info.foreign_key.split(".")
            )
            on_delete = field_info.ondelete if field_info.ondelete else "CASCADE"

            constraint_sql = (
                f"FOREIGN KEY (`{col_name}`) "
                f"REFERENCES `{referenced_table_name}`(`{referenced_column_name}`) "
                f"ON DELETE {on_delete}"
            )
            constraints.append(constraint_sql)
        logging.debug(f"{__name__.split('.')[-1]}: Constraints: {constraints}")
        return constraints