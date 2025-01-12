import importlib
from pathlib import Path
import pytest

from tests.test_models.models import Hero, Team
from zprp_orm_group_1_2024z.managers.manager_type import ManagerType
from zprp_orm_group_1_2024z.migrations.core.manager import MigrationManager
from zprp_orm_group_1_2024z.migrations.core.models.base_migration import BaseMigration


def test_create_table(manager: MigrationManager):
    migration_dir = Path(manager.migration_folder)

    assert migration_dir.exists(), f"The migration directory {migration_dir} doesn't exist!"

    if manager.engine.manager_type == ManagerType.POSTGRESQL:
        manager.generate_migration("all", [Team, Hero])

        migration_files = list(migration_dir.glob("*.py"))

        for file in migration_files:
            module_name = file.stem
            print(f"{manager.migration_folder}.{module_name}")
            module = importlib.import_module(f"{manager.migration_folder}/{module_name}")
            migration: BaseMigration = module.Migration()
            assert len(migration.operations_up) == 2
