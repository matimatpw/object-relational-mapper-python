from pydantic import Field
from zprp_orm_group_1_2024z.managers.BaseManager import BaseManager
from zprp_orm_group_1_2024z.models.BaseModel import BaseModel
from zprp_orm_group_1_2024z.models.Types import PrimaryKey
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
    id: Optional[int] = Field(pri_key=True) # link this atribute to primary key
    first_name: str
    last_name: str
    salary: float
    grade: str

def main():
    BaseManager.set_connection(database_settings=DB_SETTINGS)
    Employee.objects.create_table()
    for i in range(10):
        new_employee = Employee.objects.insert(first_name="Alice", last_name="Johnson", salary=(i*100+69), grade="B")
    # new_employee = Employee.objects.insert(first_name="Alice", last_name="Johnson", salary=50000, grade="B")
    employees = Employee.objects.select('id', 'first_name', 'last_name', 'salary', 'grade')
    # Employee.objects.delete_all()
    print(employees)

if __name__ == "__main__":
    main()