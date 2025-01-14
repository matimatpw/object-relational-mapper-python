import pytest
from pydoc import importfile

from tests.migrations.utils import assert_database_state_with_migration_files
from tests.test_models.models import Hero, Team
from zprp_orm_group_1_2024z.managers.manager_type import ManagerType
from zprp_orm_group_1_2024z.migrations.core.manager import MigrationManager
from zprp_orm_group_1_2024z.migrations.core.models.base_migration import BaseMigration
from zprp_orm_group_1_2024z.migrations.core.operations.column_operations import (
    AddColumnOperation,
    DeleteColumnOperation,
)
from zprp_orm_group_1_2024z.models.BaseModel import BaseModel
from zprp_orm_group_1_2024z.models.Field import Field, Relationship


class TeamModified(BaseModel):
    __tablename__ = "teams"
    id: int = Field(primary_key=True)
    field1: int = Field(default=12)
    field2: str = Field(unique=True)
    field_added: str = Field()

    heroes: list["Hero"] = Relationship(back_populates="teams")


class TeamModified2(BaseModel):
    __tablename__ = "teams"
    id: int = Field(primary_key=True)
    field1: int = Field(default=12)
    field2: str = Field(unique=True)
    field_added: int = Field(
        nullable=False, foreign_key="heroes.id", ondelete="CASCADE"
    )

    heroes: list["Hero"] = Relationship(back_populates="teams")


def test_add_column_default(manager: MigrationManager):
    if (
        manager.engine.manager_type == ManagerType.MYSQL
        or manager.engine.manager_type == ManagerType.POSTGRESQL
        or manager.engine.manager_type == ManagerType.SQLITE
    ):
        manager.generate_migration("all", [Team, Hero])
        manager.generate_migration("add_column", [TeamModified, Hero])

        module = importfile(f"{manager.migration_folder}/002_add_column.py")
        migration: BaseMigration = module.Migration()

        assert len(migration.operations_up) == 1

        team_creation_op_up = migration.operations_up[0]
        assert isinstance(team_creation_op_up, AddColumnOperation)
        assert team_creation_op_up.table_name == "teams"
        assert team_creation_op_up.column_name == "field_added"
        assert team_creation_op_up.field_info.annotation.__name__ == "str"

        team_creation_op_down = migration.operations_down[0]
        assert isinstance(team_creation_op_down, DeleteColumnOperation)
        assert team_creation_op_down.table_name == "teams"
        assert team_creation_op_down.column_name == "field_added"

        manager.apply_migrations()
        assert_database_state_with_migration_files(manager)

        manager.rollback_migration()
        assert_database_state_with_migration_files(manager, 0)


def test_add_column_with_foreign_key(manager: MigrationManager):
    if (
        manager.engine.manager_type == ManagerType.POSTGRESQL
        or manager.engine.manager_type == ManagerType.MYSQL
    ):
        manager.generate_migration("all", [Team, Hero])
        manager.generate_migration("add_column", [TeamModified2, Hero])

        module = importfile(f"{manager.migration_folder}/002_add_column.py")
        migration: BaseMigration = module.Migration()

        assert len(migration.operations_up) == 1

        team_creation_op_up = migration.operations_up[0]
        assert isinstance(team_creation_op_up, AddColumnOperation)
        assert team_creation_op_up.table_name == "teams"
        assert team_creation_op_up.column_name == "field_added"
        assert team_creation_op_up.field_info.foreign_key == "heroes.id"
        assert team_creation_op_up.field_info.ondelete == "CASCADE"

        manager.apply_migrations()
        assert_database_state_with_migration_files(manager)

        manager.rollback_migration(2)
        assert_database_state_with_migration_files(manager, 1)
