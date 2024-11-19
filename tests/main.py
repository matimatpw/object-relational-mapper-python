from pydantic import Field
from zprp_orm_group_1_2024z.models.BaseModel import BaseModel
from typing import ClassVar, List, Type, Dict, Any, Optional, TypeVar, Generic
from zprp_orm_group_1_2024z.managers.utils import create_engine
from zprp_orm_group_1_2024z.session.session import Session


POSTGRESQL_DB_SETTINGS = {
    "host": "127.0.0.1",
    "port": "5432",
    "database": "postgres",
    "user": "postgres",
    "password": "postgres",
}

class A(BaseModel):
    __tablename__ = "table_a"
    id: Optional[int] = Field(default=0)
    field1: str
    field2: str

class B(BaseModel):
    __tablename__ = "table_b"

    id: Optional[int] = Field(default=0)
    f1: int
    f2: int


def main():
    engine = create_engine("SQLITE", ":memory:")
    # engine = create_engine("POSTGRESQL", POSTGRESQL_DB_SETTINGS)
    # engine = create_engine("MYSQL", ":memory:")
    BaseModel.create_tables(engine)

    temp = A(field1="abc", field2="abcd")
    temp2 = B(f1=12, f2=143)
    with Session(engine) as session:
        session.insert(temp)
        session.insert(temp2)

    engine.check_tables()
    results = engine.select(A)
    print(results)
    results2 = engine.select(B)
    print(results2)
    engine.clear([A, B])


if __name__ == "__main__":
    main()

