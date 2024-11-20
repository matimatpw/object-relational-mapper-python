
from zprp_orm_group_1_2024z.models.BaseModel import BaseModel

class SelectBuilder:
    def __init__(self, *args) -> None:
        self.query = "SELECT "
        for index, arg in enumerate(args):
            if index == len(args) - 1:
                self.query += arg
            else:
                self.query += f"{arg},"

    def _from(self, model: BaseModel):
        self.query += f" from {model.__tablename__}"
        return self

    def fetch_all(self):
        return f"{self.query};"

    def fetch_one(self):
        return f"{self.query} LIMIT 1;"

    def fetch_n(self, n):
        return f"{self.query} LIMIT {n};"