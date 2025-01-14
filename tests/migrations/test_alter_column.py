import pytest
from pydoc import importfile

from tests.migrations.utils import assert_database_state_with_migration_files
from tests.test_models.models import Country, Hero, Team
from zprp_orm_group_1_2024z.managers.manager_type import ManagerType
from zprp_orm_group_1_2024z.migrations.core.manager import MigrationManager
from zprp_orm_group_1_2024z.migrations.core.models.base_migration import BaseMigration
from zprp_orm_group_1_2024z.migrations.core.operations.column_operations import AlterColumnOperation
from zprp_orm_group_1_2024z.models.BaseModel import BaseModel
from zprp_orm_group_1_2024z.models.Field import Field, Relationship

class TeamModified(BaseModel):
    __tablename__ = "teams"
    id: int = Field(primary_key=True)
    field1: int = Field(default=12)
    field2: int = Field(unique=False)

    heroes: list["Hero"] = Relationship(back_populates="teams")

class CountryModified(BaseModel):
    __tablename__ = "countries"
    id: int = Field(primary_key=True)
    field1: int = Field(default=12)
    field_foreign: int = Field(nullable=False, foreign_key="heroes.id", ondelete="CASCADE")

    heroes: list["Hero"] = Relationship(back_populates="teams")


def test_alter_column_default(manager: MigrationManager):
    if manager.engine.manager_type == ManagerType.MYSQL or manager.engine.manager_type == ManagerType.POSTGRESQL:
        manager.generate_migration("all", [Team, Hero])
        manager.generate_migration("alter_column", [TeamModified, Hero])

        module = importfile(f"{manager.migration_folder}/002_alter_column.py")
        migration: BaseMigration = module.Migration()

        assert len(migration.operations_up) == 1
        assert len(migration.operations_down) == 1

        team_creation_op_up = migration.operations_up[0]
        assert isinstance(team_creation_op_up, AlterColumnOperation)
        assert team_creation_op_up.table_name == "teams"
        assert team_creation_op_up.column_name == "field2"

        assert team_creation_op_up.field_info.annotation.__name__ == "int"
        assert not team_creation_op_up.field_info.unique

        manager.apply_migrations()
        assert_database_state_with_migration_files(manager)

        manager.rollback_migration(2)
        assert_database_state_with_migration_files(manager, 1)


def test_alter_column_foreign_key(manager: MigrationManager):
    if manager.engine.manager_type == ManagerType.MYSQL or manager.engine.manager_type == ManagerType.POSTGRESQL:
        manager.generate_migration("all", [Team, Hero, Country])
        manager.generate_migration("alter_column", [CountryModified, Team, Hero])

        module = importfile(f"{manager.migration_folder}/002_alter_column.py")
        migration: BaseMigration = module.Migration()

        assert len(migration.operations_up) == 1
        assert len(migration.operations_down) == 1

        team_creation_op_up = migration.operations_up[0]
        assert isinstance(team_creation_op_up, AlterColumnOperation)
        assert team_creation_op_up.table_name == "countries"
        assert team_creation_op_up.column_name == "field_foreign"
        assert team_creation_op_up.field_info.foreign_key == "heroes.id"
        assert team_creation_op_up.field_info.ondelete == "CASCADE"

        manager.apply_migrations()
        assert_database_state_with_migration_files(manager)

        manager.rollback_migration(2)
        assert_database_state_with_migration_files(manager, 1)

        manager.rollback_migration(1)
        assert_database_state_with_migration_files(manager, 0)
