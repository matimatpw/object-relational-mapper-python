from zprp_orm_group_1_2024z.models.BaseModel import BaseModel
from zprp_orm_group_1_2024z.models.Field import Field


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
    "user": 'user',
    "password": 'password',
    "db": 'database',
    'port': 3306
}

class Player(BaseModel):
    __tablename__ = "players"
    id: int = Field(primary_key=True)
    name: str = Field()
    age: int = Field()
