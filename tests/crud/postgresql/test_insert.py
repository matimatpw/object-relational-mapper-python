import pytest
from tests.utils import Player
from zprp_orm_group_1_2024z.models.BaseModel import BaseModel
from zprp_orm_group_1_2024z.session.session import Session

def test_insert_default(session_postgresql: Session):
    session = session_postgresql
    player = Player(name="Daniel", age=21)
    session.insert(player)
    result = session.select(Player)
    assert len(result) == 1
    assert result[0].id == 1
    assert result[0].name == "Daniel"


def test_insert_with_id_in_object(session_postgresql: Session):
    session = session_postgresql
    player = Player(id=3, name="Daniel", age=22)
    session.insert(player)
    result = session.select(Player)
    assert len(result) == 1
    assert result[0].id == 3
    assert result[0].name == "Daniel"
