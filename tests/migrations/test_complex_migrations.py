import pytest
from datetime import datetime
from pydoc import importfile

from tests.migrations.utils import assert_database_state_with_migration_files
from tests.test_models.models import Country, DependentOnDependentHero, DependentOnHero, Hero, Team
from zprp_orm_group_1_2024z.managers.manager_type import ManagerType
from zprp_orm_group_1_2024z.migrations.core.manager import MigrationManager
from zprp_orm_group_1_2024z.migrations.core.models.base_migration import BaseMigration
from zprp_orm_group_1_2024z.migrations.core.operations.column_operations import AlterColumnOperation
from zprp_orm_group_1_2024z.migrations.core.operations.table_operations import CreateTableOperation
from zprp_orm_group_1_2024z.models.BaseModel import BaseModel
from zprp_orm_group_1_2024z.models.Field import Field, Relationship

class TeamModified(BaseModel):
    __tablename__ = "teams"
    id: int = Field(primary_key=True)
    field1: int = Field(default=12)
    field2: int = Field(unique=False)
    country_id: int = Field(foreign_key="countries.id")

    heroes: list["Hero"] = Relationship(back_populates="teams")

class TeamFieldUnique(BaseModel):
    __tablename__ = "teams"
    id: int = Field(primary_key=True)
    field1: int = Field(default=12)
    field2: str = Field(unique=False)

    heroes: list["Hero"] = Relationship(back_populates="teams")

class CountryModified(BaseModel):
    __tablename__ = "countries"
    id: int = Field(primary_key=True)
    field1: int | None = Field(default=12, nullable=True)
    field_foreign: int = Field(nullable=False, foreign_key="heroes.id", ondelete="CASCADE")
    field_date: datetime = Field()

    heroes: list["Hero"] = Relationship(back_populates="teams")


def test_multiple_migrations(manager: MigrationManager):
    if manager.engine.manager_type == ManagerType.MYSQL or manager.engine.manager_type == ManagerType.POSTGRESQL:

        manager.generate_migration("all", [Team, Hero, Country])
        module = importfile(f"{manager.migration_folder}/001_all.py")
        migration: BaseMigration = module.Migration()
        assert len(migration.operations_up) == 3
        assert len(migration.operations_down) == 3
        assert isinstance(migration.operations_up[0], CreateTableOperation)

        manager.generate_migration("all2", [Hero, CountryModified, TeamModified])
        module = importfile(f"{manager.migration_folder}/002_all2.py")
        migration: BaseMigration = module.Migration()
        assert len(migration.operations_up) == 4
        assert len(migration.operations_down) == 4

        manager.generate_migration("all3", [Hero, CountryModified, TeamModified])
        module = importfile(f"{manager.migration_folder}/003_all3.py")
        migration: BaseMigration = module.Migration()
        assert len(migration.operations_up) == 0
        assert len(migration.operations_down) == 0

        manager.apply_migrations()
        assert_database_state_with_migration_files(manager)

        manager.rollback_migration(2)
        assert_database_state_with_migration_files(manager, 1)


def test_multiple_change(manager: MigrationManager):
    if manager.engine.manager_type == ManagerType.MYSQL or manager.engine.manager_type == ManagerType.POSTGRESQL:
        manager.generate_migration("all", [Team, Hero, Country, DependentOnDependentHero, DependentOnHero])
        module = importfile(f"{manager.migration_folder}/001_all.py")
        migration: BaseMigration = module.Migration()

        assert len(migration.operations_up) == 5
        assert len(migration.operations_down) == 5
        assert isinstance(migration.operations_up[0], CreateTableOperation)

        manager.generate_migration("all2", [TeamFieldUnique, Hero, Country, DependentOnDependentHero, DependentOnHero])
        module = importfile(f"{manager.migration_folder}/002_all2.py")
        migration: BaseMigration = module.Migration()

        assert len(migration.operations_up) == 1
        assert len(migration.operations_down) == 1
        assert isinstance(migration.operations_up[0], AlterColumnOperation)
        assert migration.operations_up[0].table_name == "teams"
        assert migration.operations_up[0].column_name == "field2"
        assert not migration.operations_up[0].field_info.unique and migration.operations_up[0].field_info.unique is not None

        manager.apply_migrations()
        assert_database_state_with_migration_files(manager)

        manager.rollback_migration(2)
        assert_database_state_with_migration_files(manager, 1)
