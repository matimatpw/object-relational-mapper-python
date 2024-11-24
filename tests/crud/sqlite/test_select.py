import pytest
from tests.utils import Hero, Person, Player, Team
from zprp_orm_group_1_2024z.crud.select import select
from zprp_orm_group_1_2024z.session.session import Session


@pytest.fixture
def session(session_sqlite: Session):
    session = session_sqlite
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


def test_select_where(session: Session):
    statement = select(Player).where(Player.age > 20).fetch_all()
    result = session.exec(statement)
    assert len(result) == 2

def test_select_where_like(session: Session):
    statement = select(Player).where(Player.name.like("Daniel")).fetch_all()
    result = session.exec(statement)
    assert len(result) == 1
    assert result[0]['name'] == "Daniel"

def test_select_multiple_where(input_data, session: Session):
    statement = select(Hero).where(Hero.id > 4).fetch_all()
    result = session.exec(statement)
    assert len(result) == 3

    statement = select(Hero).where((Hero.id > 4) & (Hero.team_id != None)).fetch_all()
    print(statement.statement)
    result = session.exec(statement)
    assert len(result) == 2

    statement = select(Hero).where((Hero.id > 4) & (Hero.team_id != None) & (Hero.team_id == 5)).fetch_all()
    result = session.exec(statement)
    assert len(result) == 1

def test_select_single_join(input_data, session: Session):
    statement = select(Hero).fetch_all()
    result = session.exec(statement)
    assert len(result) == 7

    statement = select(Hero).join(Team, Team.id == Hero.team_id).fetch_all()
    result = session.exec(statement)
    assert len(result) == 5



def test_select_multiple_joins(input_data, session: Session):
    statement = select(Person).join(Hero, Hero.id == Person.hero_id).fetch_all()
    result = session.exec(statement)
    assert len(result) == 5

    statement = select(Person).join(Hero, Hero.id == Person.hero_id).join(Team, Team.id == Hero.team_id).fetch_all()
    result = session.exec(statement)
    assert len(result) == 4


def test_select_multiple_join_multiple_where(input_data, session: Session):
    statement = (select(Person)
                 .join(Hero, Hero.id == Person.hero_id)
                 .join(Team, Team.id == Hero.team_id)
                 .where((Person.f1 == 15) & (Person.hero_id != None) | (Person.id == 2) & (Person.f1 == 5))
                 .fetch_all())
    result = session.exec(statement)
    assert len(result) == 2


def test_select_order_by(input_data, session: Session):
    statement = (select(Person).order_by([Person.f1.desc(), Person.f2.asc()]).fetch_all())
    result = session.exec(statement)
    assert len(result) == 5

    previous_f1 = float('inf')
    previous_f2 = float('-inf')
    for row in result:
        print(row['f1'], previous_f1, row['f2'], previous_f2)
        assert row['f1'] <= previous_f1
        if row['f1'] == previous_f1:
            assert row['f2'] >= previous_f2
        previous_f1 = row['f1']
        previous_f2 = row['f2']