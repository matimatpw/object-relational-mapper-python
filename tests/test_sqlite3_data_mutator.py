import pytest
import sqlite3
from zprp_orm_group_1_2024z.data_mutator.base_data_mutator import InsertRow
from zprp_orm_group_1_2024z.data_mutator.sqlite3.sqlite3_data_mutator import (
    Sqlite3DataMutator,
)
from zprp_orm_group_1_2024z.db_config.sqlite3.sqlite3_db_config import SQLite3DbConfig


# Mock configuration for SQLite3 database using an in-memory database
class MockSQLite3DbConfig:
    db_path = ":memory:"


@pytest.fixture
def setup_database(monkeypatch):
    # Patch the configuration to use the mock database
    monkeypatch.setattr(SQLite3DbConfig, "get_instance", lambda: MockSQLite3DbConfig())

    # Setup in-memory SQLite3 database
    mutator = Sqlite3DataMutator()

    # Ensure the table creation happens in the same connection context
    with sqlite3.connect(mutator.config.db_path) as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS test_table (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                age INTEGER
            )
            """
        )
        conn.commit()

    yield mutator  # Provide the mutator to tests


def test_insert_row(setup_database):
    mutator = setup_database
    # Prepare data for insertion
    row_data = [
        InsertRow(name="name", value="John Doe"),
        InsertRow(name="age", value="30"),
    ]

    # Insert the row
    mutator.insert_row("test_table", row_data)

    # Verify insertion
    with sqlite3.connect(mutator.config.db_path) as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM test_table WHERE name = ?", ("John Doe",))
        result = cursor.fetchone()

    assert result is not None, "Row was not inserted."
    assert result[1] == "John Doe", "Name value does not match."
    assert result[2] == 30, "Age value does not match."
