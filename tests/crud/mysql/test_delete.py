import pytest
from tests.utils import Player, Manager, Team, Manager2
from zprp_orm_group_1_2024z.session.session import Session

def test_delete_one_default(session_mysql: Session):
    session = session_mysql
    player = Player(id=1, name="Daniel", age=20)
    session.insert(player)
    result = session.select(Player)
    assert len(result) == 1
    assert result[0].id == 1
    session.delete(player)
    result = session.select(Player)
    assert len(result) == 0

def test_delete_one_with_id(session_mysql: Session):
    session = session_mysql
    player = Player(name="Daniel", age=20)
    session.insert(player)
    result = session.select(Player)
    assert len(result) == 1
    assert result[0].id == 1
    session.delete(Player, 1)
    result = session.select(Player)
    assert len(result) == 0

def test_delete_all_default(session_mysql: Session):
    session = session_mysql
    player1 = Player(name="Daniel", age=20)
    player2 = Player(name="Daniel", age=20)
    session.insert(player1)
    session.insert(player2)
    result = session.select(Player)
    assert len(result) == 2
    session.delete(Player)
    result = session.select(Player)
    assert len(result) == 0


def test_on_delete_cascade(session_mysql: Session):
    session = session_mysql

    team = Team(field1="Legia", field2="Warszawa")

    manager = Manager(security_number="123456789", team_id=1)

    session.insert(team)
    session.insert(manager)

    result = session.select(Manager)
    assert len(result) == 1
    assert result[0].id == 1
    assert result[0].team_id == 1

    result2 = session.select(Team)
    assert len(result2) == 1
    assert result2[0].id == 1
    assert result2[0].field1 == "Legia"

    session.delete(Team)

    result = session.select(Manager)
    assert len(result) == 0

# def test_on_delete_cascade_false(session_mysql: Session):
#     session = session_mysql

#     team = Team(field1="Legia", field2="Warszawa")

#     manager = Manager2(security_number="123456789", team_id=1)

#     session.insert(team)
#     session.insert(manager)

#     result = session.select(Manager2)
#     assert len(result) == 1
#     assert result[0].id == 1
#     assert result[0].team_id == 1

#     session.delete(Team) #TODO should not delete manager2 but deletes some how (incorrect SQL query prolly)

#     result = session.select(Manager2)
#     assert len(result) == 1