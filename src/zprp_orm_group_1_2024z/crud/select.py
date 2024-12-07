from typing import List
from zprp_orm_group_1_2024z.models.BaseModel import BaseModel
from zprp_orm_group_1_2024z.models.Field import FieldInfo
from zprp_orm_group_1_2024z.crud.utils import BinaryExpression


class Select:
    def __init__(self, statement, model) -> None:
        self.statement = statement
        self.model = model


class SelectBuilder:
    def __init__(self, fields: List[FieldInfo]) -> None:
        if not fields:
            raise ValueError("No fields provided for the SELECT query")

        self.query = "SELECT "
        table_aliases = {}
        field_counts = {}

        for field in fields:
            field_count = field_counts.get(field.field_name, 0)
            field.alias = f"{field.field_name}_{field_count}" if field_count else None
            field_counts[field.field_name] = field_counts.get(field.field_name, 0) + 1

        for index, field in enumerate(fields):
            table_name = field.model.__tablename__
            table_alias = table_aliases.setdefault(table_name, table_name)

            if field.alias:
                field_str = f"{table_alias}.{field.field_name} AS {field.alias}"
            else:
                field_str = f"{table_alias}.{field.field_name}"

            if index == len(fields) - 1:
                self.query += field_str
            else:
                self.query += field_str + ", "

        primary_model = fields[0].model
        self.model = primary_model
        self.query += f" FROM {primary_model.__tablename__}"

    def join(self, model: BaseModel, predicate: BinaryExpression):
        self.query += (
            f" JOIN {model.__tablename__} ON {process_binary_expression(predicate)}"
        )
        return self

    def where(self, predicate: BinaryExpression):
        self.query += f" WHERE {process_binary_expression(predicate)}"
        return self

    def order_by(self, fields: List[FieldInfo]):
        """Add ORDER BY clause to the query."""
        if not fields:
            raise ValueError("No fields provided for ORDER BY")

        self.query += " ORDER BY "

        for index, field in enumerate(fields):
            table_name = field.model.__tablename__
            if field.alias:
                field_str = f"{field.alias}"
            else:
                field_str = f"{table_name}.{field.field_name}"

            field_str += f" {field.order}"

            if index == len(fields) - 1:
                self.query += field_str
            else:
                self.query += field_str + ", "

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
            for field_name, field_info in arg.db_fields().items():
                field_info.field_name = field_name
                field_info.model = arg
                formatted_args.append(field_info)
    return SelectBuilder(formatted_args)


def process_binary_expression(predicate: BinaryExpression):
    left = predicate.left
    if isinstance(left, BinaryExpression):
        left_query = f"({process_binary_expression(left)})"
    else:
        if left.alias:
            left_query = f"{left.alias}"
        else:
            left_query = f"{left.model.__tablename__}.{left.field_name}"

    operator = predicate.operator

    right = predicate.right
    if isinstance(right, BinaryExpression):
        right_query = f"({process_binary_expression(right)})"
    else:
        if right is None:
            right_query = "NULL"
            operator = "IS" if operator == "==" else "IS NOT"
        elif isinstance(right, FieldInfo):
            if right.alias:
                right_query = f"{right.alias}"
            else:
                right_query = f"{right.model.__tablename__}.{right.field_name}"
        else:
            right_query = f"{right}"

    return f"{left_query} {operator} {right_query}"
