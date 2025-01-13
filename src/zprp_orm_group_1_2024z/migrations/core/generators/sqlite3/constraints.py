from zprp_orm_group_1_2024z.migrations.core.generators.interfaces import BaseConstraintsTranslator
from zprp_orm_group_1_2024z.migrations.core.operations.constraint_operation import (
    CheckConstraint,
    ConstraintType,
)

class SQLiteConstraintsTranslator(BaseConstraintsTranslator):
    translation_map = {
        ConstraintType.PRIMARY_KEY: lambda _: "PRIMARY KEY",
        ConstraintType.UNIQUE: lambda _: "UNIQUE",
        ConstraintType.NOT_NULL: lambda _: "NOT NULL",
        ConstraintType.FOREIGN_KEY: lambda constraint: SQLiteConstraintsTranslator.translate_foreign_key_constraint(constraint),
    }

    @staticmethod
    def translate_foreign_key_constraint(foreign_key_info) -> str:
        referenced_table, referenced_column = foreign_key_info.split(".")
        return f"FOREIGN KEY ({referenced_column}) REFERENCES {referenced_table} ({referenced_column})"
