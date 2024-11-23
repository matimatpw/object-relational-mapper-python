from zprp_orm_group_1_2024z.crud.select import select
from zprp_orm_group_1_2024z.managers.i_base_manager import BaseManagerInterface
from zprp_orm_group_1_2024z.models.BaseModel import BaseModel
from typing import ClassVar, List, Type, Dict, Any, Optional, TypeVar, Generic
from zprp_orm_group_1_2024z.managers.engine import create_engine
from zprp_orm_group_1_2024z.session.session import Session
from zprp_orm_group_1_2024z.models.Field import Field, Relationship
from pprint import pprint
import logging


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
    id: int = Field(primary_key=True, nullable=False)
    field1: str = Field()
    field2: str = Field()


class Hero(BaseModel):
    __tablename__ = "heroes"

    id: int = Field(primary_key=True)
    f1: int = Field(default=0)
    f2: int = Field(default=0)
    # team_id: int = Field(foreign_key="teams.id")
    # team: Team = Relationship(back_populates="teams")


def run_test_statements(engine: BaseManagerInterface):
    print(f"{engine.manager_type.name} results:\n")
    BaseModel.create_tables(engine)
    print(f"Tables created for:{engine.manager_type.name}")

    team1 = Team(field1="abc", field2="abcd")
    team2 = Team(field1="abc", field2="abcdasdsad")
    hero1 = Hero(f1=12, f2=143)

    with Session(engine) as session:
        session.insert(team1)
        session.insert(team2)
        session.insert(hero1)

        statement = select(Team).fetch_one()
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
    engine.clear([Team, Hero])

def test_mysql(engine: BaseManagerInterface):
    # logging.DEBUG("MYSQL TEST type")
    print(f"DATABASE -> {engine.manager_type.name} <- CONNECTED")



def run_test_delete(engine: BaseManagerInterface):
    team1 = Team(id=0, field1="abc", field2="abcd")

    Team.create_tables(engine)

    def fetch_one_team():
        statement = select(Team).fetch_one()
        result = session.exec(statement)
        pprint(result)

    with Session(engine) as session:
        session.insert(team1)
        fetch_one_team()

        session.delete(team1)
        fetch_one_team()


def run_test_update(engine: BaseManagerInterface):
    team1 = Team(id=0, field1="abc", field2="abcd")
    Team.create_tables(engine)

    def fetch_one_team():
        statement = select(Team).fetch_one()
        result = session.exec(statement)
        pprint(result)

    with Session(engine) as session:
        session.insert(team1)
        fetch_one_team()

        team1.field1 = "bca"
        session.update(team1)
        fetch_one_team()


def main():
    sqlite_engine = create_engine("SQLITE", SQLITE_DB_SETTINGS)
    postgresql_engine = create_engine("POSTGRESQL", POSTGRESQL_DB_SETTINGS)
    mysql_engine = create_engine("MYSQL", MY_SQL_DB_SETTINGS)

    # run_test_statements(sqlite_engine)
    # print("\n\n\n")
    # run_test_statements(postgresql_engine)
    # print("\n\n\n\n\n")
    run_test_statements(sqlite_engine)
    print("\n\n\n")
    run_test_statements(postgresql_engine)
    print("\n\n\n\n\n")
    run_test_statements(mysql_engine)
    print("\n\n")

    test_mysql(sqlite_engine)
    test_mysql(postgresql_engine)
    test_mysql(mysql_engine)
    run_test_delete(sqlite_engine)
    run_test_update(sqlite_engine)


if __name__ == "__main__":
    main()
