import pytest
from tests.utils import MY_SQL_DB_SETTINGS, POSTGRESQL_DB_SETTINGS, SQLITE_DB_SETTINGS, Player
from zprp_orm_group_1_2024z.models.BaseModel import BaseModel
from zprp_orm_group_1_2024z.managers.engine import create_engine
from zprp_orm_group_1_2024z.session.session import Session
from zprp_orm_group_1_2024z.models.Field import Field

@pytest.fixture(autouse=True)
def session_sqlite():
    engine = create_engine("SQLITE", SQLITE_DB_SETTINGS)
    BaseModel.create_tables(engine)
    with Session(engine) as session:
        yield session
    BaseModel.clear_tables(engine)

@pytest.fixture(autouse=True)
def session_postgresql():
    engine = create_engine("POSTGRESQL", POSTGRESQL_DB_SETTINGS)
    BaseModel.create_tables(engine)
    with Session(engine) as session:
        yield session
    print("drop table")
    BaseModel.clear_tables(engine)

@pytest.fixture(autouse=True)
def session_mysql():
    engine = create_engine("MYSQL", MY_SQL_DB_SETTINGS)
    BaseModel.create_tables(engine)
    with Session(engine) as session:
        yield session
    BaseModel.clear_tables(engine)