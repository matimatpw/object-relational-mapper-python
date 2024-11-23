from zprp_orm_group_1_2024z.models.Field import FieldInfo
from zprp_orm_group_1_2024z.models.utils import BinaryExpression

class Select:
    def __init__(self, statement, model) -> None:
        self.statement = statement
        self.model = model


class SelectBuilder:
    def __init__(self, fields: list[FieldInfo]) -> None:
        self.query = "SELECT "
        self.model = fields[0].model
        for index, field in enumerate(fields):
            print(field.field_name)
            if index == len(fields) - 1:
                self.query += field.field_name
            else:
                self.query += f"{field.field_name},"
        self.query += f" from {self.model.__tablename__}"

    # def join(self, )
    #     pass

    def where(self, predicate: BinaryExpression):
        self.query += f" WHERE {predicate.left.model.__tablename__}.{predicate.left.field_name} {predicate.operator} "
        if isinstance(predicate.right, FieldInfo):
            self.query += f"{predicate.right.model.__tablename__}.{predicate.right.field_name}"
        else:
            self.query += f"{predicate.right}"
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
    formatted_args = []
    for arg in args:
        if isinstance(arg, FieldInfo):
            formatted_args.append(arg)
        else:
            for field_name, field_info in arg.model_fields.items():
                field_info.field_name = field_name
                field_info.model = arg
                formatted_args.append(field_info)
    return SelectBuilder(formatted_args)