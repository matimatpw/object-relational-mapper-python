import pytest
from tests.utils import Player
from zprp_orm_group_1_2024z.session.session import Session

def test_update_default(session_postgresql: Session):
    session = session_postgresql
    player1 = Player(id=1, name="Daniel", age=20)
    player2 = Player(id=2, name="Daniel2", age=20)
    session.insert(player1)
    session.insert(player2)
    result = session.select(Player)
    assert len(result) == 2
    assert result[1].name == "Daniel2"
    player2.name = "DanielUpdated"
    session.update(player2)
    result = session.select(Player)
    assert result[0].name == "Daniel"
    assert result[1].name == "DanielUpdated"

def test_update_multiple_fields(session_postgresql: Session):
    session = session_postgresql
    player1 = Player(id=1, name="Daniel", age=20)
    player2 = Player(id=2, name="Daniel2", age=20)
    session.insert(player1)
    session.insert(player2)
    result = session.select(Player)
    assert len(result) == 2
    assert result[1].name == "Daniel2"
    assert result[1].age == 20
    player2.name = "DanielUpdated"
    player2.age = 23
    result = session.update(player2)
    assert result.name == "DanielUpdated"
    assert result.age == 23

def test_update_with_dict(session_postgresql: Session):
    session = session_postgresql
    player1 = Player(id=1, name="Daniel", age=20)
    player2 = Player(id=2, name="Daniel2", age=20)
    session.insert(player1)
    session.insert(player2)
    result = session.select(Player)
    assert len(result) == 2
    assert result[1].name == "Daniel2"
    assert result[1].age == 20
    update_dict = {"name": "DanielUpdated", "age": "23"}
    result = session.update(Player, update_dict, 2)
    assert result.name == "DanielUpdated"
    assert result.age == 23