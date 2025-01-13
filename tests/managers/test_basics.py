import pytest
from tests.test_models.models import Country
from tests.utils import SQLITE_DB_SETTINGS, Player, Hero
from zprp_orm_group_1_2024z.managers.sqlite.sqlite_manager import SQLiteManager
from zprp_orm_group_1_2024z.managers.engine import create_engine
from zprp_orm_group_1_2024z.session.session import Session
from zprp_orm_group_1_2024z.models.BaseModel import DeclarativeMeta


def test_create_table(session: Session):
    """Test table creation."""
    result = session.get_tables()
    result.sort()
    assert result is not None, "Table should be created successfully"
    assert result[0] == Country.__tablename__, "Table name should match __tablename__"


def test_insert(session: Session):
    """Test inserting data into a table."""
    mock_instance = Player(name="John Doe", age=30)
    session.insert(mock_instance)

    # Verify insertion
    result = session.select(Player)
    assert len(result) == 1, "One row should be inserted"
    assert result[0].name == "John Doe", "Inserted name should match"
    assert result[0].age == 30, "Inserted age should match"


def test_create_engine():
    """Test the creation of an SQLite engine."""
    engine = create_engine("SQLITE", SQLITE_DB_SETTINGS)

    # Check engine attributes
    assert engine is not None, "Engine should be created"
    assert engine.manager_type == SQLiteManager.manager_type, "Engine should use SQLite"
    assert engine.connection is not None, "Engine should have an active connection"
