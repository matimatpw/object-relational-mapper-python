from zprp_orm_group_1_2024z.models.BaseModel import BaseModel
from typing import ClassVar, List, Type, Dict, Any, Optional, TypeVar, Generic
from zprp_orm_group_1_2024z.managers.engine import create_engine
from zprp_orm_group_1_2024z.session.session import Session
from zprp_orm_group_1_2024z.models.Field import Field


POSTGRESQL_DB_SETTINGS = {
    "host": "127.0.0.1",
    "port": "5432",
    "database": "postgres",
    "user": "postgres",
    "password": "postgres",
}

class A(BaseModel):
    __tablename__ = "table_a"
    id: int = Field(primary_key=True)
    field1: str = Field()
    field2: str = Field()

class B(BaseModel):
    __tablename__ = "table_b"

    id: int = Field(primary_key=True)
    f1: int = Field(default=0)
    f2: int = Field(default=0)


def main():
    engine = create_engine("SQLITE", ":memory:")
    # engine = create_engine("POSTGRESQL", POSTGRESQL_DB_SETTINGS)
    # engine = create_engine("MYSQL", ":memory:")
    BaseModel.create_tables(engine)

    temp = A(field1="abc", field2="abcd")
    temp3 = A(field1="abc", field2="abcdasdsad")
    temp2 = B(f1=12, f2=143)
    with Session(engine) as session:
        session.insert(temp)
        session.insert(temp2)
        session.insert(temp3)

    engine.check_tables()
    results = engine.select(A)
    print(results)
    results2 = engine.select(B)
    print(results2)
    engine.clear([A, B])


if __name__ == "__main__":
    main()

