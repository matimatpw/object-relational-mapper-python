import pytest
from pydoc import importfile

from tests.migrations.utils import assert_database_state_with_migration_files
from tests.test_models.models import DependentOnDependentHero, DependentOnHero, Hero, Team
from zprp_orm_group_1_2024z.managers.manager_type import ManagerType
from zprp_orm_group_1_2024z.migrations.core.manager import MigrationManager
from zprp_orm_group_1_2024z.migrations.core.models.base_migration import BaseMigration
from zprp_orm_group_1_2024z.migrations.core.operations.table_operations import CreateTableOperation, DropTableOperation
from zprp_orm_group_1_2024z.models.BaseModel import BaseModel
from zprp_orm_group_1_2024z.models.Field import Field


def test_create_table_default(manager: MigrationManager):
    if manager.engine.manager_type == ManagerType.MYSQL:
        manager.generate_migration("all", [Team, Hero])

        module = importfile(f"{manager.migration_folder}/001_all.py")
        migration: BaseMigration = module.Migration()

        assert len(migration.operations_up) == 2
        assert len(migration.operations_down) == 2

        team_creation_op_up = migration.operations_up[0]
        assert isinstance(team_creation_op_up, CreateTableOperation)
        assert team_creation_op_up.table_name == "teams"
        assert len(team_creation_op_up.fields.items()) == 3

        team_creation_op_down = migration.operations_down[0]
        assert isinstance(team_creation_op_down, DropTableOperation)
        assert team_creation_op_down.table_name == "heroes"

        manager.apply_migrations()
        assert_database_state_with_migration_files(manager)

        manager.rollback_migration()
        assert_database_state_with_migration_files(manager, 0)



def test_create_table_when_already_exists(manager: MigrationManager):
    if manager.engine.manager_type == ManagerType.MYSQL:
        manager.generate_migration("all", [Team, Hero])
        manager.generate_migration("nothing", [Team, Hero])

        module = importfile(f"{manager.migration_folder}/002_nothing.py")
        migration: BaseMigration = module.Migration()

        assert len(migration.operations_up) == 0
        assert len(migration.operations_down) == 0

        manager.apply_migrations()
        assert_database_state_with_migration_files(manager)

        manager.rollback_migration()
        assert_database_state_with_migration_files(manager, 0)


def test_create_tables_with_multiple_foreign_keys(manager: MigrationManager):
    if manager.engine.manager_type == ManagerType.MYSQL:
        manager.generate_migration("all", [DependentOnDependentHero, Team, Hero, DependentOnHero])

        module = importfile(f"{manager.migration_folder}/001_all.py")
        migration: BaseMigration = module.Migration()

        assert len(migration.operations_up) == 4
        assert len(migration.operations_down) == 4

        assert isinstance(migration.operations_up[0], CreateTableOperation)
        assert migration.operations_up[0].table_name == "teams"
        assert isinstance(migration.operations_up[1], CreateTableOperation)
        assert migration.operations_up[1].table_name == "heroes"
        assert isinstance(migration.operations_up[2], CreateTableOperation)
        assert migration.operations_up[2].table_name == "dependent_hero"
        assert isinstance(migration.operations_up[3], CreateTableOperation)
        assert migration.operations_up[3].table_name == "dependent_on_dependent_hero"

        manager.apply_migrations()
        assert_database_state_with_migration_files(manager)

        manager.rollback_migration()
        assert_database_state_with_migration_files(manager, 0)


class TeamLinked(BaseModel):
    __tablename__ = "teams"
    id: int = Field(primary_key=True)

class HeroLinked(BaseModel):
    __tablename__ = "heroes"
    id: int = Field(primary_key=True)

class TeamHeroLink(BaseModel):
    __tablename__ = "teams_heroes"
    id: int = Field(primary_key=True)
    hero_id: int = Field(foreign_key="teams.id")
    team_id: int = Field(foreign_key="heroes.id")


def test_create_tables_with_linking_table(manager: MigrationManager):
    if manager.engine.manager_type == ManagerType.MYSQL or manager.engine.manager_type == ManagerType.POSTGRESQL:
        manager.generate_migration("all", [TeamHeroLink, TeamLinked, HeroLinked])

        module = importfile(f"{manager.migration_folder}/001_all.py")
        migration: BaseMigration = module.Migration()

        assert len(migration.operations_up) == 3
        assert len(migration.operations_down) == 3

        assert isinstance(migration.operations_up[2], CreateTableOperation)
        assert migration.operations_up[2].table_name == "teams_heroes"

        manager.apply_migrations()
        assert_database_state_with_migration_files(manager)

        manager.rollback_migration()
        assert_database_state_with_migration_files(manager, 0)
