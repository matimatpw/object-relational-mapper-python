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
        return f"""CreateTableOperation(table_name="{self.table_name}", fields={generate_fields_string(self.fields)})"""


@dataclass(frozen=True)
class DropTableOperation(TableOperation):

    def stringify_to_migration(self) -> str:
        return f"""DropTableOperation(table_name="{self.table_name}", fields={generate_fields_string(self.fields)})"""


def generate_fields_string(fields: dict[str, FieldInfo]):
    fields_string: str = "{\n"
    for index, (field_name, field_info) in enumerate(fields.items()):
        fields_string += (
            f'"{field_name}": {get_field_info_migration_string(field_name, field_info)}'
        )
        if index != len(fields):
            fields_string += ",\n"
    fields_string += "}"
    return fields_string
