from zprp_orm_group_1_2024z.managers.BaseManager import BaseManager
from zprp_orm_group_1_2024z.models.BaseModel import BaseModel
from typing import ClassVar, List, Type, Dict, Any, Optional, TypeVar, Generic

DB_SETTINGS = {
    'host': '127.0.0.1',
    'port': '5432',
    'database': 'mydatabase',
    'user': 'myuser',
    'password': 'mysecretpassword'
}

class Employee(BaseModel):
    __tablename__ = "employees"
    first_name: str
    last_name: str
    salary: float
    grade: str

def main():
    BaseManager.set_connection(database_settings=DB_SETTINGS)
    BaseManager.create_table(Employee)
    new_employee = BaseManager.insert(Employee, first_name="Alice", last_name="Johnson", salary=50000, grade="B")
    employees = BaseManager.select(Employee, 'id', 'first_name', 'last_name', 'salary', 'grade')
    print(employees)

if __name__ == "__main__":
    main()