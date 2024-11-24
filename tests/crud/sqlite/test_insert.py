import pytest
from tests.utils import Player
from zprp_orm_group_1_2024z.session.session import Session

def test_insert_default(session_sqlite: Session):
    session = session_sqlite
    player = Player(name="Daniel", age=20)
    session.insert(player)
    result = session.select(Player)
    assert len(result) == 1
    assert result[0].id == 1
    assert result[0].name == "Daniel"

def test_insert_with_id_in_object(session_sqlite: Session):
    session = session_sqlite
    player = Player(id=3, name="Daniel", age=20)
    session.insert(player)
    result = session.select(Player)
    assert len(result) == 1
    assert result[0].id == 3
    assert result[0].name == "Daniel"
