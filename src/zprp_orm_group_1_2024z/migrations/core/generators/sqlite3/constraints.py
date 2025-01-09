from zprp_orm_group_1_2024z.migrations.core.generators.interfaces import (
    BaseConstraintsTranslator,
)
from zprp_orm_group_1_2024z.migrations.core.operations.constraint_operation import (
    Constraint,
    ConstraintType,
)


class Sqlite3ConstraintsTranslator(BaseConstraintsTranslator):
    translation_map = {
        ConstraintType.PRIMARY_KEY: lambda: "PRIMARY KEY",
        ConstraintType.UNIQUE: lambda: "UNIQUE",
        ConstraintType.NOT_NULL: lambda: "NOT NULL",
    }

    # TODO: i guess i dont need to do this, parent class implements it
    @staticmethod
    def translate_constraint_operation(operation: Constraint) -> str:
        """
        Translate a constraint operation using the translation_map defined
        by the inheriting class.
        """

        translator_function = BaseConstraintsTranslator.translation_map.get(
            operation.constraint_type
        )

        if not translator_function:
            raise ValueError(f"Unsupported operation type: {operation.constraint_type}")

        return translator_function(operation)

    @staticmethod
    def convert_constraint_to_SQL(constraint: Constraint) -> str:
        """Convert a given constraint to a SQLite3 SQL string"""
        if constraint.constraint_type == ConstraintType.PRIMARY_KEY:
            return "PRIMARY KEY"
        elif constraint.constraint_type == ConstraintType.UNIQUE:
            return "UNIQUE"
        elif constraint.constraint_type == ConstraintType.FOREIGN_KEY:
            constraint = cast(ForeignKeyConstraint, constraint)
            return (
                f"FOREIGN KEY ({', '.join(constraint.column_mapping.keys())}) REFERENCES"
                f" {constraint.referenced_table} ({', '.join(constraint.column_mapping.values())})"
            )
        elif constraint.constraint_type == ConstraintType.CHECK:
            return f"CHECK ({cast(CheckConstraint, constraint).condition})"
        elif constraint.constraint_type == ConstraintType.NOT_NULL:
            return "NOT NULL"
        else:
            raise UnsupportedConstraintError(
                f"Constraints of type {constraint.constraint_type} are not supported by SQLite3"
            )
