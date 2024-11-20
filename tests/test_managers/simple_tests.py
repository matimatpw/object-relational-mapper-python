import pytest
from zprp_orm_group_1_2024z.managers.sqlite_manager import SQLiteManager
from zprp_orm_group_1_2024z.models.BaseModel import BaseModel
from zprp_orm_group_1_2024z.managers.engine import create_engine
from zprp_orm_group_1_2024z.session.session import Session
from zprp_orm_group_1_2024z.models.Field import Field

# Define mock models
class MockModel(BaseModel):
    __tablename__ = "mock_model"
    id: int = Field(primary_key=True)
    name: str = Field()
    age: int = Field()

@pytest.fixture
def setup_engine():
    """Fixture to set up the SQLite engine and mock model."""
    engine = create_engine("SQLITE", ":memory:")
    BaseModel.create_tables(engine)  # Create tables for all models
    yield engine  # Provide the engine to tests
    engine.clear([MockModel])  # Clean up after tests

def test_create_table(setup_engine):
    """Test table creation."""
    engine = setup_engine

    with engine.connection.cursor() as cursor:
        cursor.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name=?",
            (MockModel.__tablename__,),
        )
        result = cursor.fetchone()

    assert result is not None, "Table should be created successfully"
    assert result[0] == MockModel.__tablename__, "Table name should match __tablename__"

def test_insert(setup_engine):
    """Test inserting data into a table."""
    engine = setup_engine
    mock_instance = MockModel(id=1, name="John Doe", age=30)

    with Session(engine) as session:
        session.insert(mock_instance)

        # Verify insertion
        result = engine.select(MockModel, id=1)
        assert len(result) == 1, "One row should be inserted"
        assert result[0].name == "John Doe", "Inserted name should match"
        assert result[0].age == 30, "Inserted age should match"

def test_create_engine():
    """Test the creation of an SQLite engine."""
    engine = create_engine("SQLITE", ":memory:")

    # Check engine attributes
    assert engine is not None, "Engine should be created"
    assert engine.manager_type == SQLiteManager.manager_type, "Engine should use SQLite"
    assert engine.connection is not None, "Engine should have an active connection"
