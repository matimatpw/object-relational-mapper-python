import pytest
from pydoc import importfile

from tests.test_models.models import Hero, Team
from zprp_orm_group_1_2024z.managers.manager_type import ManagerType
from zprp_orm_group_1_2024z.migrations.core.manager import MigrationManager
from zprp_orm_group_1_2024z.migrations.core.models.base_migration import BaseMigration
from zprp_orm_group_1_2024z.migrations.core.operations.table_operations import CreateTableOperation, DropTableOperation


def test_create_table_default(manager: MigrationManager):
    if manager.engine.manager_type == ManagerType.POSTGRESQL:
        manager.generate_migration("all", [Team, Hero])

        module = importfile(f"{manager.migration_folder}/001_all.py")
        migration: BaseMigration = module.Migration()

        assert len(migration.operations_up) == 2
        assert len(migration.operations_down) == 2

        team_creation_op_up = migration.operations_up[0]
        assert isinstance(team_creation_op_up, CreateTableOperation)
        assert team_creation_op_up.table_name == "heroes"
        assert len(team_creation_op_up.fields.items()) == 5

        team_creation_op_down = migration.operations_down[0]
        assert isinstance(team_creation_op_down, DropTableOperation)
        assert team_creation_op_down.table_name == "heroes"

def test_create_table_when_already_exists(manager: MigrationManager):
    if manager.engine.manager_type == ManagerType.POSTGRESQL:
        manager.generate_migration("all", [Team, Hero])
        manager.generate_migration("nothing", [Team, Hero])

        module = importfile(f"{manager.migration_folder}/002_nothing.py")
        migration: BaseMigration = module.Migration()

        assert len(migration.operations_up) == 0
        assert len(migration.operations_down) == 0


