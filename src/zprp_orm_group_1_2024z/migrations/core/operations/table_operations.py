



from abc import ABC
from dataclasses import dataclass

from zprp_orm_group_1_2024z.migrations.core.operations.operation import Operation
from zprp_orm_group_1_2024z.models.Field import FieldInfo


@dataclass(frozen=True)
class TableOperation(Operation):
    pass

@dataclass(frozen=True)
class CreateTableOperation(TableOperation):
    fields: list[FieldInfo]

    def stringify_to_migration(self) -> str:
        pass



@dataclass(frozen=True)
class DropTableOperation(TableOperation):

    def stringify_to_migration(self) -> str:
        return f"""DROP TABLE IF EXISTS {self.table_name}"""