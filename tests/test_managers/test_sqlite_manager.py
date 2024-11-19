import pytest
from typing import Any, ClassVar, Dict, Generic, List, Optional, Type, TypeVar
from zprp_orm_group_1_2024z.managers.session import CURRENT_MANAGER, Session
from zprp_orm_group_1_2024z.managers.sqlite_manager import SQLiteBaseManager
from zprp_orm_group_1_2024z.models.BaseModel import BaseModel
from zprp_orm_group_1_2024z.models.Types import PrimaryKey
from pydantic import Field


CURRENT_MANAGER = SQLiteBaseManager


# Define a sample model for testing
class MockModel(BaseModel):
    __tablename__ = "test_table"
    id: Optional[PrimaryKey] = Field(default=None)
    name: str
    age: int


# Fixture to set up an SQLite manager
@pytest.fixture(scope="function", autouse=True)
def setup_manager():
    # Use an in-memory SQLite database for testing
    engine = create_engine(SQLiteBaseManager)
    engine.set_connection(":memory:")
    BaseModel.classes.create_all(engine)

    with Session(engine) as session:
        session.add()


def test_create_table():
    MockModel.objects.create_table()

    with SQLiteBaseManager.connection.cursor() as cursor:
        cursor.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name=?",
            (MockModel.__tablename__,),
        )
        result = cursor.fetchone()

    assert result is not None, "The table should be created successfully"
    assert (
        result[0] == MockModel.__tablename__
    ), "The table name should match the defined __tablename__"
