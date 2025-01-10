from typing import cast
from zprp_orm_group_1_2024z.migrations.core.generators.interfaces import BaseConstraintsTranslator
from zprp_orm_group_1_2024z.migrations.core.operations.constraint_operation import (
    CheckConstraint,
    Constraint,
    ConstraintType,
    ForeignKeyConstraint,
)


class PostgresConstraintsTranslator(BaseConstraintsTranslator):
    translation_map = {
        ConstraintType.PRIMARY_KEY: lambda _: "PRIMARY KEY",
        ConstraintType.UNIQUE: lambda _: "UNIQUE",
        ConstraintType.NOT_NULL: lambda _: "NOT NULL",
        ConstraintType.FOREIGN_KEY: lambda constraint: PostgresConstraintsTranslator.translate_foreign_key_constraint(
            constraint
        ),
        # ConstraintType.CHECK: lambda constraint: PostgresConstraintsTranslator.translate_check_constraint(
        #     constraint
        # ),
    }

    @staticmethod
    def translate_foreign_key_constraint(constraint: Constraint) -> str:
        """
        Translates a foreign key constraint into PostgreSQL syntax.
        It ensures that the constraint is of type ForeignKeyConstraint and then
        returns the SQL representation.
        """
        constraint = cast(ForeignKeyConstraint, constraint)

        columns = ", ".join(constraint.column_mapping.keys())
        referenced_columns = ", ".join(constraint.column_mapping.values())

        foreign_key_sql = f"FOREIGN KEY ({columns}) REFERENCES {constraint.referenced_table} ({referenced_columns})"

        if constraint.ondelete:
            foreign_key_sql += f" ON DELETE {constraint.ondelete}"

        print("SQL -> " ,foreign_key_sql)

        return foreign_key_sql

    @staticmethod
    def translate_check_constraint(constraint: Constraint) -> str:
        """
        Translates a check constraint into PostgreSQL syntax.
        It ensures that the constraint is of type CheckConstraint and then
        returns the SQL representation.
        """
        constraint = cast(CheckConstraint, constraint)

        return f"CHECK ({constraint.condition})"
