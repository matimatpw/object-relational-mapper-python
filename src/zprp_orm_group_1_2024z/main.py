from zprp_orm_group_1_2024z.crud.select import select
from zprp_orm_group_1_2024z.managers.i_base_manager import BaseManagerInterface
from zprp_orm_group_1_2024z.migrations.core.manager import MigrationManager
from zprp_orm_group_1_2024z.migrations.core.schema_introspector.schema_introspector import SchemaIntrospector
from zprp_orm_group_1_2024z.models.BaseModel import BaseModel, DeclarativeMeta
from typing import ClassVar, List, Type, Dict, Any, Optional, TypeVar, Generic
from zprp_orm_group_1_2024z.managers.engine import create_engine
from zprp_orm_group_1_2024z.session.session import Session
from zprp_orm_group_1_2024z.models.Field import Field, Relationship
from pprint import pprint
import logging
import os
# The solution to the problem is to remove the TEXT or BLOB column from the index or unique constraint or set another field as primary key. If you can't do that, and wanting to place a limit on the TEXT or BLOB column, try to use VARCHAR type and place a limit of length on it. By default, VARCHAR is limited to a maximum of 255 characters and its limit must be specified implicitly within a bracket right after its declaration, i.e VARCHAR(200) will limit it to 200 characters long only.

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
    field2: str = Field(unique=True)
    field3: int = Field(unique=True)
    field4: int = Field(unique=True)


    heroes: list["Hero"] = Relationship(back_populates="teams")

# class Team2(BaseModel):
#     __tablename__ = "teams"
#     id: int = Field(primary_key=True)
#     field1: str = Field(default="test")
#     field_added: str = Field(unique=True)
#     field_added2: str = Field(unique=True)

#     heroes: list["Hero"] = Relationship(back_populates="teams")


class Hero(BaseModel):
    __tablename__ = "heroes"

    id: int = Field(primary_key=True)
    f1: int = Field(default=0)
    f2: str = Field(default=0)
    f4_altered: int = Field(default=0)

    team_id: int = Field(foreign_key="teams.id", ondelete="CASCADE")
    team: Team = Relationship(back_populates="heroes", related_model=Team)

def test_relationship(engine: BaseManagerInterface):

    BaseModel.create_tables(engine)

    with Session(engine) as session:

        team = Team(field1="A team", field2=2)
        hero = Hero(f1=10, team=team)

        session.insert(hero)
        session.commit()

        print("reuslts from hero.team")
        print("Hero", hero)
        print("Team", team)
        print("Hero.team", hero.team)
        print("Hero.team_id", hero.team_id)

def main():
    # sqlite_engine = create_engine("SQLITE", SQLITE_DB_SETTINGS)
    postgresql_engine = create_engine("POSTGRESQL", POSTGRESQL_DB_SETTINGS)
    # mysql_engine = create_engine("MYSQL", MY_SQL_DB_SETTINGS)

    manager = MigrationManager(postgresql_engine)
    manager.generate_migration("all", BaseModel.get_all_models())
    # manager.generate_migration("heroes", [Hero])
    # manager.apply_migrations()
    # manager.generate_migration("teams2", [Hero, Team2])
    # manager.apply_migrations()
    # manager.rollback_migration("012_create_heroes_table")
    # manager.rollback_migration("008_create_teams_table")

if __name__ == "__main__":
    main()
