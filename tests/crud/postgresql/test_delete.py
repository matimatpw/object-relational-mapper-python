import pytest
from tests.utils import Player
from zprp_orm_group_1_2024z.session.session import Session

def test_delete_one_default(session_postgresql: Session):
    session = session_postgresql
    player = Player(id=1, name="Daniel", age=20)
    session.insert(player)
    result = session.select(Player)
    assert len(result) == 1
    assert result[0].id == 1
    session.delete(player)
    result = session.select(Player)
    assert len(result) == 0

def test_delete_one_with_id(session_postgresql: Session):
    session = session_postgresql
    player = Player(name="Daniel", age=20)
    session.insert(player)
    result = session.select(Player)
    assert len(result) == 1
    assert result[0].id == 1
    session.delete(Player, 1)
    result = session.select(Player)
    assert len(result) == 0

def test_delete_all_default(session_postgresql: Session):
    session = session_postgresql
    player1 = Player(name="Daniel", age=20)
    player2 = Player(name="Daniel", age=20)
    session.insert(player1)
    session.insert(player2)
    result = session.select(Player)
    assert len(result) == 2
    session.delete(Player)
    result = session.select(Player)
    assert len(result) == 0