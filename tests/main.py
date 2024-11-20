from zprp_orm_group_1_2024z.crud.select_builder import SelectBuilder
from zprp_orm_group_1_2024z.models.BaseModel import BaseModel
from typing import ClassVar, List, Type, Dict, Any, Optional, TypeVar, Generic
from zprp_orm_group_1_2024z.managers.engine import create_engine
from zprp_orm_group_1_2024z.session.session import Session
from zprp_orm_group_1_2024z.models.Field import Field, Relationship


POSTGRESQL_DB_SETTINGS = {
    "host": "127.0.0.1",
    "port": "5432",
    "database": "postgres",
    "user": "postgres",
    "password": "postgres",
}

class Team(BaseModel):
    __tablename__ = "teams"
    id: int = Field(primary_key=True)
    field1: str = Field()
    field2: str = Field()

class Hero(BaseModel):
    __tablename__ = "heroes"

    id: int = Field(primary_key=True)
    f1: int = Field(default=0)
    f2: int = Field(default=0)
    # team_id: int = Field(foreign_key="teams.id")
    # team: Team = Relationship(back_populates="teams")


def main():
    # engine = create_engine("SQLITE", ":memory:")
    engine = create_engine("POSTGRESQL", POSTGRESQL_DB_SETTINGS)
    # engine = create_engine("MYSQL", ":memory:")
    BaseModel.create_tables(engine)

    team1 = Team(field1="abc", field2="abcd")
    team2 = Team(field1="abc", field2="abcdasdsad")
    hero1 = Hero(f1=12, f2=143)

    with Session(engine) as session:
        session.insert(team1)
        session.insert(team2)
        session.insert(hero1)
        statement = SelectBuilder("*")._from(Team).fetch_all()
        print(statement)
        result = session.exec(statement)
        print(result)

    engine.check_tables()
    teams = engine.select(Team)
    print(teams)
    heroes = engine.select(Hero)
    print(heroes)
    engine.clear([Team, Hero])


if __name__ == "__main__":
    main()

