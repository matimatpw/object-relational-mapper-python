from zprp_orm_group_1_2024z.models.BaseModel import BaseModel
from zprp_orm_group_1_2024z.models.Field import Field, Relationship


SQLITE_DB_SETTINGS = {
    "path": ":memory:",
}

POSTGRESQL_DB_SETTINGS = {
    "host": "127.0.0.1",
    "port": "5432",
    "database": "postgres",
    "user": "postgres",
    "password": "postgres",
}

MY_SQL_DB_SETTINGS = {
    "host": "localhost",
    "user": "user",
    "password": "password",
    "db": "database",
    "port": 3306,
}


class Player(BaseModel):
    __tablename__ = "players"
    id: int = Field(primary_key=True)
    name: str = Field()
    age: int = Field()


class Team(BaseModel):
    __tablename__ = "teams"
    id: int = Field(primary_key=True)
    field1: str = Field(default="field1")
    field2: str = Field(default="field2")


class Hero(BaseModel):
    __tablename__ = "heroes"

    id: int = Field(primary_key=True)
    f1: int = Field(default=0)
    f2: int = Field(default=0)

    team_id: int | None = Field(foreign_key="teams.id")


class Person(BaseModel):
    __tablename__ = "people"

    id: int = Field(primary_key=True)
    f1: int = Field(default=0)
    f2: int = Field(default=0)

    hero_id: int | None = Field(foreign_key="heroes.id")


class User(BaseModel):
    __tablename__ = "users"
    id: int = Field(primary_key=True)
    field1: str = Field(default="field1")
    field2: str = Field(default="field2")

    posts: list["Post"] = Relationship(back_populates="user")


class Post(BaseModel):
    __tablename__ = "posts"
    id: int = Field(primary_key=True)
    name: str = Field(default="field1")

    user_id: int = Field(foreign_key="users.id")
    user: User | None = Relationship(back_populates="posts", related_model=User)



class Manager(BaseModel):
    __tablename__ = "managers"

    id: int = Field(primary_key=True)
    f1: int = Field(default=0)

    security_number: str = Field(unique=True)
    team_id: int | None = Field(foreign_key="teams.id", ondelete="CASCADE")


class Manager2(BaseModel):
    __tablename__ = "managers"

    id: int = Field(primary_key=True)
    f1: int = Field(default=0)

    security_number: str = Field(unique=True)
    team_id: int | None = Field(foreign_key="teams.id", ondelete="SET NULL")