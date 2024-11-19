# from pydantic import Field
from pydantic import Field
from zprp_orm_group_1_2024z.managers.BaseManager import BaseManager
from zprp_orm_group_1_2024z.managers.sqlite_manager import SQLiteBaseManager
from zprp_orm_group_1_2024z.models.BaseModel import BaseModel
from zprp_orm_group_1_2024z.models.Types import PrimaryKey
from typing import ClassVar, List, Type, Dict, Any, Optional, TypeVar, Generic
import random

from zprp_orm_group_1_2024z.session.session import Session

DB_SETTINGS = {
    "host": "127.0.0.1",
    "port": "5432",
    "database": "postgres",
    "user": "postgres",
    "password": "postgres",
}


# def main():
#     BaseManager.set_connection(database_settings=DB_SETTINGS)
#     Employee.objects.create_table()
#     for i in range(10):
#         new_employee = Employee.objects.insert(
#             first_name="Alice", last_name="Johnson", salary=(i * 100 + 69), grade="B"
#         )
#     # new_employee = Employee.objects.insert(first_name="Alice", last_name="Johnson", salary=50000, grade="B")
#     employees = Employee.objects.select(
#         "id", "first_name", "last_name", "salary", "grade"
#     )
#     # Employee.objects.delete_all()
#     print(employees)


# class Employee(BaseModel):
#     __tablename__ = "employees"
#     id: Optional[PrimaryKey] = Field(default=None)
#     first_name: str
#     last_name: str
#     salary: float
#     grade: str


def main():
    class A(BaseModel):
        __tablename__ = "table_a"
        id: Optional[PrimaryKey] = Field( default=None)
        field1: str
        field2: str

    class B(A):
        __tablename__ = "table_b"
        id: Optional[PrimaryKey] = Field( default=None)
        f1: int
        f2: int

    engine = SQLiteBaseManager()
    engine.set_connection(":memory:")

    temp = A(field1="abc", field2="abcd")
    temp2 = A(field1="abc", field2="abcd")

    BaseModel.create_tables(engine)

    with Session(engine) as session:
        # for x in range(3):
        #     temp = A(field1="a"*x, field2=random.choice([1,2,3])) #fiel1 is random string
        session.insert(temp)
        session.insert(temp2)

    engine.get_atribs_info(temp)
    engine.get_atribs_info(temp2)
    engine.check_tables()
    results = engine.select(A)
    print(results)


if __name__ == "__main__":
    main()

