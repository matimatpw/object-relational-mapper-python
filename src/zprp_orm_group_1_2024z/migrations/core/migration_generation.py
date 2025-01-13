from zprp_orm_group_1_2024z.migrations.core.operations.operation import Operation


class MigrationGenerator:

    def generate_migration_file(
        self, operations_up: list[Operation], operations_down: list[Operation]
    ):
        operations_up_string: str = self._get_operations_string(operations_up)
        operations_down_string: str = self._get_operations_string(operations_down)
        return f"""
from zprp_orm_group_1_2024z.migrations.core.models.base_migration import BaseMigration
from zprp_orm_group_1_2024z.models.Field import FieldInfo
from zprp_orm_group_1_2024z.migrations.core.operations import *
from datetime import datetime


class Migration(BaseMigration):
    operations_up = {operations_up_string}

    operations_down = {operations_down_string}

"""

    def _get_operations_string(self, operations: list[Operation]):
        operations_string = "[\n"
        for index, operation in enumerate(operations):
            operations_string += operation.stringify_to_migration()
            if index != (len(operations) - 1):
                operations_string += ", "
            operations_string += "\n"

        operations_string += "]"
        return operations_string
