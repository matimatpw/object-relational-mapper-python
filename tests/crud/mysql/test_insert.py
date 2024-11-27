import pytest
from tests.utils import Player, Manager,Team
from zprp_orm_group_1_2024z.session.session import Session

def test_insert_default(session_mysql: Session):
    session = session_mysql
    player = Player(name="Daniel", age=20)
    session.insert(player)
    result = session.select(Player)
    assert len(result) == 1
    assert result[0].id == 1
    assert result[0].name == "Daniel"

def test_insert_with_id_in_object(session_mysql: Session):
    session = session_mysql
    player = Player(id=3, name="Daniel", age=20)
    session.insert(player)
    result = session.select(Player)
    assert len(result) == 1
    assert result[0].id == 3
    assert result[0].name == "Daniel"

def test_insert_multiple(session_mysql: Session):
    session = session_mysql

    player1 = Player(name="Daniel", age=20)
    player2 = Player(name="Marek", age=30)
    player3 = Player(name="Marek", age=25)

    session.insert(player1)
    session.insert(player2)
    session.insert(player3)

    result = session.select(Player)
    assert len(result) == 3
    assert result[0].id == 1
    assert result[1].id == 2
    assert result[2].id == 3

    assert result[0].name == "Daniel"
    assert result[1].name == "Marek"
    assert result[2].name == "Marek"

    assert result[0].age == 20
    assert result[1].age == 30
    assert result[2].age == 25


def test_manager(session_mysql: Session):
    session = session_mysql

    manager1 = Manager(security_number="123456789")
    session.insert(manager1)

    result = session.select(Manager)
    assert len(result) == 1
    assert result[0].id == 1
    assert result[0].security_number == "123456789"


def test_unique_constraint_correct(session_mysql: Session):
    session = session_mysql

    manager1 = Manager(security_number="123456789")
    manager2 = Manager(security_number="123456780")
    session.insert(manager1)
    session.insert(manager2)

    result = session.select(Manager)
    assert len(result) == 2
    assert result[0].id == 1
    assert result[1].id == 2

    assert result[0].security_number == "123456789"
    assert result[1].security_number == "123456780"

def test_unique_constraint_fail(session_mysql: Session):
    session = session_mysql

    manager1 = Manager(security_number="123456789")
    manager2 = Manager(security_number="123456789")
    session.insert(manager1)
    assert len(session.select(Manager)) == 1
    with pytest.raises(Exception):
        session.insert(manager2)


def test_foreign_key_correct(session_mysql: Session):
    session = session_mysql

    team = Team(field1="Legia", field2="Warszawa")

    manager = Manager(security_number="123456789", team_id=1)
    session.insert(team)
    session.insert(manager)

    result = session.select(Manager)
    assert len(result) == 1
    assert session.select(Team)[0].id == 1
    assert result[0].id == 1
    assert result[0].security_number == "123456789"
    assert result[0].team_id == 1



def test_foreign_key_fail(session_mysql: Session):
    session = session_mysql

    team = Team(field1="Legia", field2="Warszawa")

    manager = Manager(security_number="123456789", team_id=1)

    with pytest.raises(Exception):
        session.insert(manager)


