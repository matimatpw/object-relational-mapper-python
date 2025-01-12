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
        ConstraintType.FOREIGN_KEY: lambda constraint: PostgresConstraintsTranslator.translate_foreign_key_constraint(constraint),
    }

    @staticmethod
    def translate_foreign_key_constraint(foreign_key_info, fi_ondelete) -> str:
        """
        Translates a foreign key constraint into PostgreSQL syntax.
        Takes the foreign key information (in the form of a string such as "referenced_table.referenced_column")
        and returns the appropriate SQL string.
        """
        # Split the foreign key info to get the referenced table and column
        referenced_table, referenced_column = foreign_key_info.split(".")

        # Base SQL for the foreign key constraint
        foreign_key_sql = f"FOREIGN KEY ({referenced_column}) REFERENCES {referenced_table} ({referenced_column})"

        # Add ON DELETE clause if specified
        if fi_ondelete:
            foreign_key_sql += f" ON DELETE {fi_ondelete.upper()}"

        return foreign_key_sql


    @staticmethod
    def translate_check_constraint(constraint: Constraint) -> str:
        """
        Translates a check constraint into PostgreSQL syntax.
        It ensures that the constraint is of type CheckConstraint and then
        returns the SQL representation.
        """
        pass
