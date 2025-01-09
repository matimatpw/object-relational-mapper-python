from zprp_orm_group_1_2024z.migrations.core.generators.interfaces import (
    BaseConstraintsTranslator,
)
from zprp_orm_group_1_2024z.migrations.core.operations.constraint_operation import (
    Constraint,
    ConstraintType,
)


class Sqlite3ConstraintsTranslator(BaseConstraintsTranslator):
    translation_map = {
        # TODO: i guess i should change so labmda uses operation
        ConstraintType.PRIMARY_KEY: lambda: "PRIMARY KEY",
        ConstraintType.UNIQUE: lambda: "UNIQUE",
        ConstraintType.NOT_NULL: lambda: "NOT NULL",
    }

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
