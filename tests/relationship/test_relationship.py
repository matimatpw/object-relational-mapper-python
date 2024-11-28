import pytest

from tests.utils import User, Post
from zprp_orm_group_1_2024z.models.BaseModel import BaseModel
from zprp_orm_group_1_2024z.session.session import Session


@pytest.mark.parametrize(
    "session",
    [
        pytest.param("session_sqlite", id="SQLite Session"),
        pytest.param("session_mysql", id="MySQL Session"),
        pytest.param("session_postgresql", id="PostgreSQL Session"),
    ],
)
def test_relationship_in_child(session: Session, request):
    session = request.getfixturevalue(session)

    team_field1 = "field1"
    team_field2 = "field2"

    user = User(field1=team_field1, field2=team_field2)
    post = Post(name="hero1", user=user)

    session.insert(post)
    related_user = post.user

    assert related_user.id is not None
    assert related_user.field1 == team_field1
    assert related_user.field2 == team_field2
