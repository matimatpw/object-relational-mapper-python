from zprp_orm_group_1_2024z.managers import BaseManager
from zprp_orm_group_1_2024z.models import BaseModel
from typing import List, Type, Dict, Any, Optional, TypeVar, Generic


DB_SETTINGS = {
    'host': '127.0.0.1',
    'port': '5432',
    'database': 'mydatabase',
    'user': 'myuser',
    'password': 'mysecretpassword'
}

class Employee(BaseModel):
    table_name = "employees"
    id: Optional[int]
    first_name: str
    last_name: str
    salary: float
    grade: str

def main():
    BaseManager.set_connection(database_settings=DB_SETTINGS)
    new_employee = Employee.objects.insert(first_name="Alice", last_name="Johnson", salary=50000, grade="B")
    print("Inserted Employee:", new_employee)

if __name__ == "__main__":
    main()