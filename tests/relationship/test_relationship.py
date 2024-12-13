import pytest

from tests.utils import User, Post
from zprp_orm_group_1_2024z.models.BaseModel import BaseModel
from zprp_orm_group_1_2024z.session.session import Session


def test_relationship_in_child(session: Session):
    team_field1 = "field1"
    team_field2 = "field2"

    user = User(field1=team_field1, field2=team_field2)
    post = Post(name="hero1", user=user)

    session.insert(post)
    session.commit()
    related_user = post.user

    assert related_user.id is not None
    assert related_user.field1 == team_field1
    assert related_user.field2 == team_field2


def test_relationship_in_child(session: Session):
    team_field1 = "field1"
    team_field2 = "field2"

    post1 = Post(name="post1")
    post2 = Post(name="post2")
    user = User(field1=team_field1, field2=team_field2, posts=[post1, post2])

    session.insert(user)
    session.commit()  # no need for that

    posts = user.posts
    assert len(posts) == 2
    for post in posts:
        assert post.id is not None
