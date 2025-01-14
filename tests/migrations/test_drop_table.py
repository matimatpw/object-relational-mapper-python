import pytest
from pydoc import importfile

from tests.migrations.utils import assert_database_state_with_migration_files
from tests.test_models.models import Hero, Team
from zprp_orm_group_1_2024z.managers.manager_type import ManagerType
from zprp_orm_group_1_2024z.migrations.core.manager import MigrationManager
from zprp_orm_group_1_2024z.migrations.core.models.base_migration import BaseMigration
from zprp_orm_group_1_2024z.migrations.core.operations.table_operations import CreateTableOperation, DropTableOperation


def test_drop_table_default(manager: MigrationManager):
    if manager.engine.manager_type == ManagerType.MYSQL or manager.engine.manager_type == ManagerType.POSTGRESQL:
        manager.generate_migration("all", [Team, Hero])
        manager.generate_migration("drop_all", [])

        module = importfile(f"{manager.migration_folder}/002_drop_all.py")
        migration: BaseMigration = module.Migration()

        assert len(migration.operations_up) == 2

        team_creation_op_up = migration.operations_up[0]
        assert isinstance(team_creation_op_up, DropTableOperation)
        assert team_creation_op_up.table_name == "heroes"

        team_creation_op_down = migration.operations_down[0]
        assert isinstance(team_creation_op_down, CreateTableOperation)
        assert team_creation_op_down.table_name == "teams"
        assert len(team_creation_op_down.fields.items()) == 3

        manager.apply_migrations()
        assert_database_state_with_migration_files(manager)

        manager.rollback_migration()
        assert_database_state_with_migration_files(manager, 0)

