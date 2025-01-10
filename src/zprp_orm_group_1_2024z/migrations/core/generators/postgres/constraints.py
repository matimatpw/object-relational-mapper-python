from typing import cast
from zprp_orm_group_1_2024z.migrations.core.generators.interfaces import (
    BaseConstraintsTranslator,
)
from zprp_orm_group_1_2024z.migrations.core.operations.constraint_operation import (
    CheckConstraint,
    Constraint,
    ConstraintType,
    ForeignKeyConstraint,
)
from typing import cast


class PostgresConstraintsTranslator(BaseConstraintsTranslator):
    translation_map = {
        ConstraintType.PRIMARY_KEY: lambda _: "PRIMARY KEY",
        ConstraintType.UNIQUE: lambda _: "UNIQUE",
        ConstraintType.NOT_NULL: lambda _: "NOT NULL",
        ConstraintType.FOREIGN_KEY: lambda constraint: PostgresConstraintsTranslator.translate_foreign_key_constraint(
            constraint
        ),
        ConstraintType.CHECK: lambda constraint: PostgresConstraintsTranslator.translate_check_constraint(
            constraint
        ),
    }

    @staticmethod
    def translate_foreign_key_constraint(constraint: Constraint) -> str:
        # it should be ensured that this constraint is of type ForeignKeyConstraint
        constraint = cast(ForeignKeyConstraint, constraint)
        # return (
        #     f"FOREIGN KEY ({', '.join(constraint.column_mapping.keys())}) REFERENCES"
        #     f" {constraint.referenced_table} ({', '.join(constraint.column_mapping.values())})"
        # )
        pass

    @staticmethod
    def translate_check_constraint(constraint: Constraint) -> str:
        # it should be ensured that this constraint is of type CheckConstraint
        # constraint = cast(CheckConstraint, constraint)
        # return f"CHECK ({constraint.condition})"
        pass