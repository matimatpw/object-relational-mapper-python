from dataclasses import dataclass

from zprp_orm_group_1_2024z.migrations.core.operations.operation import Operation
from zprp_orm_group_1_2024z.migrations.core.operations.utils import (
    get_field_info_migration_string,
)
from zprp_orm_group_1_2024z.models.Field import FieldInfo


@dataclass(frozen=True)
class TableOperation(Operation):
    fields: dict[str, FieldInfo]


@dataclass(frozen=True)
class CreateTableOperation(TableOperation):

    def stringify_to_migration(self) -> str:
        fields_string: str = "{\n"
        for index, (field_name, field_info) in enumerate(self.fields.items()):
            fields_string += f'"{field_name}": {get_field_info_migration_string(field_name, field_info)}'
            if index != len(self.fields):
                fields_string += ",\n"
        fields_string += "}"
        return f"""CreateTableOperation(table_name="{self.table_name}", fields={fields_string})"""


@dataclass(frozen=True)
class DropTableOperation(TableOperation):

    def stringify_to_migration(self) -> str:
        fields_string: str = "{\n"
        for index, (field_name, field_info) in enumerate(self.fields.items()):
            fields_string += f'"{field_name}": {get_field_info_migration_string(field_name, field_info)}'
            if index != len(self.fields):
                fields_string += ",\n"
        fields_string += "}"
        return f"""DropTableOperation(table_name="{self.table_name}", fields={fields_string})"""
