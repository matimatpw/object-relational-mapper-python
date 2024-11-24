from zprp_orm_group_1_2024z.crud.select import select
from zprp_orm_group_1_2024z.managers.i_base_manager import BaseManagerInterface
from zprp_orm_group_1_2024z.models.BaseModel import BaseModel
from typing import ClassVar, List, Type, Dict, Any, Optional, TypeVar, Generic
from zprp_orm_group_1_2024z.managers.engine import create_engine
from zprp_orm_group_1_2024z.session.session import Session
from zprp_orm_group_1_2024z.models.Field import Field, Relationship
from pprint import pprint
import logging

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
    "user": 'user',
    "password": 'password',
    "db": 'database',
    'port': 3306
}


class Team(BaseModel):
    __tablename__ = "teams"
    id: int = Field(primary_key=True)
    field1: str = Field(default="test")
    field2: int = Field(unique=True)


class Hero(BaseModel):
    __tablename__ = "heroes"

    id: int = Field(primary_key=True)
    f1: int = Field(default=0)
    f2: int = Field(default=0)

    team_id: int | None = Field(foreign_key="teams.id", ondelete="CASCADE")  # Hero references Team


    # team: Team = Relationship(back_populates="teams")


def run_test_statements(engine: BaseManagerInterface):
    print(f"{engine.manager_type.name} results:\n")
    BaseModel.create_tables(engine)
    print(f"Tables created for:{engine.manager_type.name}")

    team1 = Team(field1="abc", field2="abcd")
    team2 = Team(field1="abc", field2="abcdasdsad", xd="x", x="x")
    hero1 = Hero(f1=12, f2=143, team_id=1)

    with Session(engine) as session:
        session.insert(team1)
        session.insert(team2)
        session.insert(hero1)

        statement = select(Team.id).where(Team.id > 1).fetch_all()
        result = session.exec(statement)
        pprint(result)

    with Session(engine) as session2:
        tables = engine.get_tables()
        print("Tables in database:")
        for table in tables:
            print(table)
        teams = session2.select(Team)
        pprint(teams)
        heroes = session2.select(Hero)
        pprint(heroes)

    # BaseModel.clear_tables(engine)


def test_decorators(engine: BaseManagerInterface):
    print(f"{engine.manager_type.name} results:\n")
    BaseModel.create_tables(engine)
    print(f"Tables created for:{engine.manager_type.name}")
    # insert a team
    with Session(engine) as session:

        team = Team(field1="A Team", field2=6)
        # team2 = Team(field1="A Team", field2=2)
        session.insert(team)
        session.commit()
        # session.insert(team2)
        # session.commit()

        # insert a hero associated with the team
        hero = Hero(team_id=1, f1=10)
        session.insert(hero)
        session.commit()

        microsoft_teams = select(Team).fetch_all()
        heros = select(Hero).fetch_all()
        result = session.exec(microsoft_teams)
        pprint(result)
        result = session.exec(heros)
        pprint(result)
        # Delete the team
        print("Deleting the ...")
        session.delete(hero)
        session.commit()

        statement = select(Team).fetch_all()
        result = session.exec(statement)
        pprint(result)
        statement = select(Hero).fetch_all()
        result = session.exec(statement)
        pprint(result)

    BaseModel.clear_tables(engine)



def main():
    # sqlite_engine = create_engine("SQLITE", SQLITE_DB_SETTINGS)
    # postgresql_engine = create_engine("POSTGRESQL", POSTGRESQL_DB_SETTINGS)
    mysql_engine = create_engine("MYSQL", MY_SQL_DB_SETTINGS)
    # print(Team.id)
    # run_test_statements(sqlite_engine)
    # print("\n\n\n")
    # run_test_statements(postgresql_engine)
    # print("\n\n\n")
    # run_test_statements(mysql_engine)
    # print("\n")
    # test_decorators(sqlite_engine)
    test_decorators(mysql_engine)
    # test_decorators(postgresql_engine)
    # BaseModel.clear_tables(postgresql_engine)




if __name__ == "__main__":
    main()
