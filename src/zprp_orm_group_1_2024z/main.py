from zprp_orm_group_1_2024z.migrations.core.manager import MigrationManager
from zprp_orm_group_1_2024z.models.BaseModel import BaseModel
from zprp_orm_group_1_2024z.managers.engine import create_engine
from zprp_orm_group_1_2024z.models.Field import Field, Relationship
import logging
from datetime import datetime

logging.basicConfig(level=logging.DEBUG)

POSTGRESQL_DB_SETTINGS = {
    "host": "127.0.0.1",
    "port": "5432",
    "database": "postgres",
    "user": "postgres",
    "password": "postgres",
}

SQLITE_DB_SETTINGS = {
    "path": ":memory:",
}

MY_SQL_DB_SETTINGS = {
    "host": "localhost",
    "user": "user",
    "password": "password",
    "db": "database",
    "port": 3306,
}


class Team(BaseModel):
    __tablename__ = "teams"
    id: int = Field(primary_key=True)
    field1: int = Field(default=12)
    field2: str = Field(unique=False, default="test", nullable=True)

    heroes: list["Hero"] = Relationship(back_populates="teams")

class Team2(BaseModel):
    __tablename__ = "teams"
    id: int = Field(primary_key=True)
    # field1: int = Field(unique=True, nullable=True, foreign_key="heroes.id", ondelete="CASCADE")
    field_added: str = Field(unique=True, default="asdad", nullable=False)

    # x : str = Field(unique=False, nullable=True, default="aaaaa")
    # x2 : str = Field(unique=False, nullable=True)

    heroes: list["Hero"] = Relationship(back_populates="teams")
class Team3(BaseModel):
    __tablename__ = "teams"
    id: int = Field(primary_key=True)
    field1: str = Field(default="test")
    field3_added: str = Field(unique=True)

    heroes: list["Hero"] = Relationship(back_populates="teams")


class Hero(BaseModel):
    __tablename__ = "heroes"

    id: int = Field(primary_key=True)
    f1: int = Field(default=0)
    f2: str = Field(default=0)
    f4_altered: int = Field(default=0)

    team_id: int = Field(foreign_key="teams.id", ondelete="CASCADE")
    team: Team = Relationship(back_populates="heroes", related_model=Team)


def main():
    sqlite_engine = create_engine("SQLITE", SQLITE_DB_SETTINGS)
    # postgresql_engine = create_engine("POSTGRESQL", POSTGRESQL_DB_SETTINGS)
    # mysql_engine = create_engine("MYSQL", MY_SQL_DB_SETTINGS)

    manager = MigrationManager(sqlite_engine, "migrations")
    # manager.generate_migration("all", BaseModel.subclasses)
    # manager.generate_migration("teams2", [Team2])
    manager.generate_migration(f"teams_{datetime.now()}", [Hero, Team2])
    # manager.generate_migration("teams4", [Hero, Team3])
    manager.apply_migrations()
    # manager.rollback_migration("012_create_heroes_table")
    # manager.rollback_migration("008_create_teams_table")

if __name__ == "__main__":
    main()
