import pytest
from tests.utils import Player
from zprp_orm_group_1_2024z.crud.select import select
from zprp_orm_group_1_2024z.session.session import Session


@pytest.fixture
def session(session_postgresql: Session):
    session = session_postgresql
    player1 = Player(name="Daniel", age=20)
    player2 = Player(name="Marek", age=30)
    player3 = Player(name="Marek", age=25)

    session.insert(player1)
    session.insert(player2)
    session.insert(player3)
    yield session


def test_select_default(session: Session):
    statement = select(Player).fetch_all()
    result = session.exec(statement)
    assert len(result) == 3

def test_select_where(session: Session):
    statement = select(Player).where(Player.age > 20).fetch_all()
    result = session.exec(statement)
    assert len(result) == 2

def test_select_where_like(session: Session):
    statement = select(Player).where(Player.name.like("Daniel")).fetch_all()
    result = session.exec(statement)
    print(result)
    assert len(result) == 1
    assert result[0]['name'] == "Daniel"

def test_select_fetch_one(session: Session):
    statement = select(Player).fetch_one()
    result = session.exec(statement)
    assert len(result) == 1
    assert result[0]['name'] == "Daniel"

def test_select_fetch_n(session: Session):
    statement = select(Player).fetch_n(2)
    result = session.exec(statement)
    assert len(result) == 2
    assert result[0]['name'] == "Daniel"