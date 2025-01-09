import pytest
from unittest.mock import MagicMock


from zprp_orm_group_1_2024z.migrations.core.generators.sqlite3.columns import (
    Sqlite3ColumnTranslator,
)
from zprp_orm_group_1_2024z.migrations.core.operations.column_operations import (
    AddColumnOperation,
    BaseColumn,
    DeleteColumnOperation,
)
from zprp_orm_group_1_2024z.migrations.core.operations.constraint_operation import (
    CheckConstraint,
    ForeignKeyConstraint,
    NotNullConstraint,
    PrimaryKeyConstraint,
    UniqueConstraint,
)


@pytest.fixture
def sample_column_with_constraints():
    column = BaseColumn(name="customer_id", data_type="INTEGER")
    column.column_constraints = [
        NotNullConstraint(table_name="customers", column_name="customer_id"),
        UniqueConstraint(table_name="customers", column_name="customer_id"),
        PrimaryKeyConstraint(table_name="customers", column_name="customer_id"),
    ]
    return column


@pytest.fixture
def sample_column_with_foreign_key_and_check_constraints():
    column = BaseColumn(name="customer_id", data_type="INTEGER")
    foreign_key_constraint = ForeignKeyConstraint(
        table_name="customers",
        referenced_table="orders",
        column_mapping={"customer_id": "id"},
    )
    check_constraint = CheckConstraint(
        table_name="customers", condition="customer_id > 0"
    )
    column.column_constraints = [foreign_key_constraint, check_constraint]
    return column


def test_column_with_multiple_constraints(sample_column_with_constraints):
    column = sample_column_with_constraints
    constraints = column.column_constraints

    assert repr(constraints[0]) == "NotNullConstraint('NOT NULL', 'customer_id')"
    assert repr(constraints[1]) == "UniqueConstraint('UNIQUE', 'customer_id')"
    assert repr(constraints[2]) == "PrimaryKeyConstraint('PRIMARY KEY', 'customer_id')"

    assert len(constraints) == 3


def test_column_with_foreign_key_and_check_constraints(
    sample_column_with_foreign_key_and_check_constraints,
):
    column = sample_column_with_foreign_key_and_check_constraints
    constraints = column.column_constraints

    assert repr(constraints[0]) == (
        "ForeignKeyConstraint('FOREIGN KEY', 'customers', 'orders', {'customer_id': 'id'})"
    )
    assert repr(constraints[1]) == "CheckConstraint('CHECK', 'customer_id > 0')"

    assert len(constraints) == 2


def test_add_foreign_key_constraint_to_column():
    column = BaseColumn(name="product_id", data_type="INTEGER")
    foreign_key_constraint = ForeignKeyConstraint(
        table_name="products",
        referenced_table="orders",
        column_mapping={"product_id": "id"},
    )
    column.column_constraints.append(foreign_key_constraint)

    assert len(column.column_constraints) == 1
    assert repr(column.column_constraints[0]) == (
        "ForeignKeyConstraint('FOREIGN KEY', 'products', 'orders', {'product_id': 'id'})"
    )


def test_add_check_constraint_to_column():
    column = BaseColumn(name="age", data_type="INTEGER")
    check_constraint = CheckConstraint(table_name="users", condition="age >= 18")
    column.column_constraints.append(check_constraint)

    assert len(column.column_constraints) == 1
    assert repr(column.column_constraints[0]) == "CheckConstraint('CHECK', 'age >= 18')"


def test_column_wide_constraint_repr():
    constraint = NotNullConstraint(table_name="customers", column_name="customer_id")
    assert repr(constraint) == "NotNullConstraint('NOT NULL', 'customer_id')"
    constraint = UniqueConstraint(table_name="customers", column_name="email")
    assert repr(constraint) == "UniqueConstraint('UNIQUE', 'email')"


def test_constraint_ordering():
    constraint1 = NotNullConstraint(table_name="customers", column_name="customer_id")
    constraint2 = UniqueConstraint(table_name="customers", column_name="email")

    assert constraint1 < constraint2


@pytest.fixture
def add_column_operation_with_constraints():
    table = MagicMock()
    table.__name__ = "customers"

    column = BaseColumn(name="customer_id", data_type="INTEGER")

    foreign_key_constraint = ForeignKeyConstraint(
        table_name="customers",
        referenced_table="orders",
        column_mapping={"customer_id": "id"},
    )

    check_constraint = CheckConstraint(
        table_name="customers", condition="customer_id > 0"
    )

    return AddColumnOperation(
        table=table,
        column=column,
        related_foreign_key=foreign_key_constraint,
        related_check=check_constraint,
    )


# Test for Add Column operation SQL generation
def test_add_column_with_foreign_key_and_check(add_column_operation_with_constraints):
    operation = add_column_operation_with_constraints

    sql = Sqlite3ColumnTranslator.translate(operation)

    expected_sql = (
        "ALTER TABLE customers ADD COLUMN customer_id INTEGER "
        "REFERENCES orders (id) "
        "CHECK (customer_id > 0);"
    )

    assert sql == expected_sql


@pytest.fixture
def delete_column_operation():
    table = MagicMock()
    table.__tablename__ = "customers"

    column = BaseColumn(name="customer_id", data_type="INTEGER")

    return DeleteColumnOperation(
        table=table,
        column=column,
    )


def test_delete_column(delete_column_operation):
    operation = delete_column_operation

    sql = Sqlite3ColumnTranslator.translate(operation)

    expected_sql = "ALTER TABLE customers DROP COLUMN customer_id;"

    assert sql == expected_sql
