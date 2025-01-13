import pytest
import shutil
import os
from tests.utils import (
    MY_SQL_DB_SETTINGS,
    POSTGRESQL_DB_SETTINGS,
    SQLITE_DB_SETTINGS,
    Hero,
    Person,
    Team,
)
from zprp_orm_group_1_2024z.migrations.core.manager import MigrationManager
from zprp_orm_group_1_2024z.models.BaseModel import BaseModel
from zprp_orm_group_1_2024z.managers.engine import create_engine
from zprp_orm_group_1_2024z.session.session import Session

PARAM_SQLITE = "sqlite"
PARAM_MYSQL = "mysql"
PARAM_POSTGRESQL = "postgresql"


ENGINE_SETTINGS = {
    PARAM_SQLITE: ("SQLITE", SQLITE_DB_SETTINGS),
    PARAM_MYSQL: ("MYSQL", MY_SQL_DB_SETTINGS),
    PARAM_POSTGRESQL: ("POSTGRESQL", POSTGRESQL_DB_SETTINGS),
}


@pytest.fixture(
    params=[
        pytest.param(PARAM_SQLITE, id="SQLite Session"),
        pytest.param(PARAM_MYSQL, id="MySQL Session"),
        pytest.param(PARAM_POSTGRESQL, id="PostgreSQL Session"),
    ]
)
def session(request):
    engine_type = ENGINE_SETTINGS.get(request.param)
    if engine_type is None:
        raise ValueError(f"Unsupported session type: {request.param}")

    engine = create_engine(*engine_type)

    BaseModel.create_tables(engine)
    with Session(engine) as session:
        yield session
    BaseModel.clear_tables(engine)


@pytest.fixture
def input_data(request):
    session: Session = request.getfixturevalue("session")

    team1 = Team(field1="abc", field2="abcd")
    team2 = Team(field1="abc", field2="abcdasdsad")
    team3 = Team(field1="xyz", field2="mnop")
    team4 = Team(field1="lmn", field2="qrst")
    team5 = Team(field1="pqr", field2="uvwx")

    hero1 = Hero(f1=12, f2=143, team_id=1)
    hero2 = Hero(f1=12, f2=143)
    hero3 = Hero(f1=25, f2=150, team_id=3)
    hero4 = Hero(f1=30, f2=200, team_id=3)
    hero5 = Hero(f1=45, f2=250, team_id=4)
    hero6 = Hero(f1=60, f2=300)
    hero7 = Hero(f1=75, f2=350, team_id=5)

    person1 = Person(f1=5, f2=100, hero_id=3)
    person2 = Person(f1=5, f2=50, hero_id=4)
    person3 = Person(f1=15, f2=300, hero_id=5)
    person4 = Person(f1=20, f2=150, hero_id=6)
    person5 = Person(f1=1, f2=500, hero_id=7)

    session.insert(team1)
    session.insert(team2)
    session.insert(team3)
    session.insert(team4)
    session.insert(team5)

    session.insert(hero1)
    session.insert(hero2)
    session.insert(hero3)
    session.insert(hero4)
    session.insert(hero5)
    session.insert(hero6)
    session.insert(hero7)

    session.insert(person1)
    session.insert(person2)
    session.insert(person3)
    session.insert(person4)
    session.insert(person5)
    session.commit()


@pytest.fixture(
    params=[
        pytest.param(PARAM_SQLITE, id="SQLite Migration Manager"),
        pytest.param(PARAM_MYSQL, id="MySQL Migration Manager"),
        pytest.param(PARAM_POSTGRESQL, id="PostgreSQL Migration Manager"),
    ]
)
def manager(request):
    test_migrations_path: str = "tests/migrations/test_migrations"
    engine_type = ENGINE_SETTINGS.get(request.param)
    engine = create_engine(*engine_type)
    manager = MigrationManager(engine, test_migrations_path)
    yield manager
    engine.clear_tables(BaseModel.subclasses)
    if os.path.exists(test_migrations_path):
        shutil.rmtree(test_migrations_path)