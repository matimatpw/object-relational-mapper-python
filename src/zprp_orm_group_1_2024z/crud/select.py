
from zprp_orm_group_1_2024z.models.BaseModel import BaseModel

class Select:
    def __init__(self, statement, model) -> None:
        self.statement = statement
        self.model = model


class SelectBuilder:
    def __init__(self, model: BaseModel) -> None:
        self.query = "SELECT "
        self.model = model
        for index, field in enumerate(model.model_fields.items()):
            if index == len(model.model_fields.items()) - 1:
                self.query += field[0]
            else:
                self.query += f"{field[0]},"
        self.query += f" from {model.__tablename__}"

    # def join(self, )
    #     pass

    def where(self, predicate):
        return self

    def fetch_all(self):
        self.query += ";"
        return Select(self.query, self.model)

    def fetch_one(self):
        self.query += " LIMIT 1;"
        return Select(self.query, self.model)

    def fetch_n(self, n):
        self.query += f" LIMIT {n};"
        return Select(self.query, self.model)

def select(*args):
    return SelectBuilder(*args)