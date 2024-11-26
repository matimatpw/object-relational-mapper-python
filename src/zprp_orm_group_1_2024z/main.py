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
    "user": "user",
    "password": "password",
    "db": "database",
    "port": 3306,
}


class Team(BaseModel):
    __tablename__ = "teams"
    id: int = Field(primary_key=True)
    field1: str = Field(default="test")
    field2: int = Field(unique=True)

    heroes: list["Hero"] = Relationship(back_populates="teams")


class Hero(BaseModel):
    __tablename__ = "heroes"

    id: int = Field(primary_key=True)
    f1: int = Field(default=0)
    f2: int = Field(default=0)

    team_id: int | None = Field(foreign_key="teams.id", ondelete="CASCADE")
    team: Team = Relationship(back_populates="heroes")


# def run_test_statements(engine: BaseManagerInterface):
#     print(f"{engine.manager_type.name} results:\n")
#     BaseModel.create_tables(engine)
#     # print(f"Tables created for:{engine.manager_type.name}")

#     team1 = Team(field1="abc", field2="abcd")
#     team2 = Team(field1="abc", field2="abcdasdsad", xd="x", x="x")
#     team3 = Team(field1="xyz", field2="mnop")
#     team4 = Team(field1="lmn", field2="qrst")
#     team5 = Team(field1="pqr", field2="uvwx")

#     hero1 = Hero(f1=12, f2=143, team_id=1)
#     hero2 = Hero(f1=12, f2=143)
#     hero3 = Hero(f1=25, f2=150, team_id=3)
#     hero4 = Hero(f1=30, f2=200, team_id=3)
#     hero5 = Hero(f1=45, f2=250, team_id=4)
#     hero6 = Hero(f1=60, f2=300)
#     hero7 = Hero(f1=75, f2=350, team_id=5)

#     person1 = Person(f1=10, f2=100, hero_id=3)
#     person2 = Person(f1=20, f2=200, hero_id=4)
#     person3 = Person(f1=30, f2=300, hero_id=5)
#     person4 = Person(f1=40, f2=400, hero_id=6)
#     person5 = Person(f1=50, f2=500, hero_id=7)

#     with Session(engine) as session:
#         session.insert(team1)
#         session.insert(team2)
#         session.insert(hero1)
#         session.insert(hero2)
#         session.insert(team3)
#         session.insert(team4)
#         session.insert(team5)

#         session.insert(hero3)
#         session.insert(hero4)
#         session.insert(hero5)
#         session.insert(hero6)
#         session.insert(hero7)

#         session.insert(person1)
#         session.insert(person2)
#         session.insert(person3)
#         session.insert(person4)
#         session.insert(person5)

#         # statement = select(Team.id).where(Team.id > 1).fetch_all()
#         # result = session.exec(statement)
#         # pprint(result)

#     with Session(engine) as session2:
#         # tables = engine.get_tables()
#         # print("Tables in database:")
#         # for table in tables:
#         #     print(table)
#         # teams = session2.select(Team)
#         # pprint(teams)
#         statement = (select(Person.id, Person.hero_id, Hero.id, Hero.f1, Hero.team_id, Team.id)
#                      .join(Hero, Hero.id == Person.hero_id)
#                      .join(Team, Team.id == Hero.team_id)
#                      .where((Hero.f1 > 40) & (Hero.id > 5))
#                      .fetch_all())
#         print(statement.statement)
#         heroes = session2.exec(statement)
#         pprint(heroes)

#     BaseModel.clear_tables(engine)


def test_decorators(engine: BaseManagerInterface):
    print(f"{engine.manager_type.name} results:\n")
    BaseModel.create_tables(engine)
    print(f"Tables created for:{engine.manager_type.name}")
    # insert a team
    with Session(engine) as session:

        team = Team(field1="A Team", field2=2)
        # team2 = Team(field1="A Team", field2="A Team")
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


def test_relationship(engine: BaseManagerInterface):

    BaseModel.create_tables(engine)

    with Session(engine) as session:

        statement = select(Team).fetch_all()
        result = session.exec(statement)
        print("reuslts from team table")
        pprint(result)

        statement = select(Hero).fetch_all()
        result = session.exec(statement)
        print("reuslts from hero table")
        pprint(result)

        team = Team(field1="A team", field2=2)
        hero = Hero(f1=10, team=team)

        session.insert(hero)
        session.commit()

        statement = select(Team).fetch_all()
        result = session.exec(statement)
        print("reuslts from team table")
        pprint(result)

        statement = select(Hero).fetch_all()
        result = session.exec(statement)
        print("reuslts from hero table")
        pprint(result)

        print("reuslts from hero.team")
        # should print updated team, but prints the old one
        print(hero.team)


# def test_sqlmodel():
#     from sqlmodel import SQLModel, Session, create_engine as engine_create, Field, select
#     from typing import Optional

#     # Define models
#     class Department(SQLModel, table=True):
#         id: Optional[int] = Field(default=None, primary_key=True)
#         name: str
#         employees: List["Employee"] = Relationship(back_populates="department")

#     class Employee(SQLModel, table=True):
#         id: Optional[int] = Field(default=None, primary_key=True)
#         name: str
#         department_id: Optional[int] = Field(default=None, foreign_key="department.id")
#         department: Optional[Department] = Relationship(back_populates="employees")

#     # Create a database engine
#     DATABASE_URL = "sqlite:///example.db"  # Replace with your database URL
#     engine = engine_create(DATABASE_URL)

#     # Create tables
#     SQLModel.metadata.create_all(engine)

#     # Query with join
#     with Session(engine) as session:

#         team = Team(field1="A Team", field2=6)
#         # team2 = Team(field1="A Team", field2=2)
#         session.insert(team)
#         session.commit()
#         # session.insert(team2)
#         # session.commit()

#         # insert a hero associated with the team
#         hero = Hero(team_id=1, f1=10)
#         session.insert(hero)
#         session.commit()

#         # Add Employees
#         employee1 = Employee(name="Alice", department_id=department1.id)
#         employee2 = Employee(name="Bob", department_id=department2.id)
#         employee3 = Employee(name="Charlie", department_id=department2.id)
#         employee4 = Employee(name="Diana", department_id=department3.id)
#         session.add_all([employee1, employee2, employee3, employee4])
#         session.commit()

#         statement = select(Employee)
#         # statement = (
#         #     select(Employee.id, Employee.name, Department.id, Department.name)
#         #     .join(Department, Employee.department_id == Department.id)
#         # )
#         print(statement)
#         results = session.exec(statement).all()
#         print(results)
#         for result in results:
#             print(result)


def main():
    sqlite_engine = create_engine("SQLITE", SQLITE_DB_SETTINGS)
    # postgresql_engine = create_engine("POSTGRESQL", POSTGRESQL_DB_SETTINGS)
    # mysql_engine = create_engine("MYSQL", MY_SQL_DB_SETTINGS)
    # print(Team.id)
    # run_test_statements(sqlite_engine)
    # print(expression)
    # print("\n\n\n")
    # run_test_statements(postgresql_engine)
    # print("\n\n\n")
    # run_test_statements(mysql_engine)
    # print("\n")
    # test_decorators(sqlite_engine)
    test_relationship(sqlite_engine)
    # test_decorators(postgresql_engine)
    # BaseModel.clear_tables(postgresql_engine)
    #
    # test_relationship(sqlite_engine)


if __name__ == "__main__":
    main()
