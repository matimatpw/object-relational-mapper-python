from zprp_orm_group_1_2024z.models.Field import FieldInfo
from zprp_orm_group_1_2024z.migrations.core.generators.interfaces import (
    BaseConstraintsTranslator,
)
from zprp_orm_group_1_2024z.migrations.core.operations.constraint_operation import (
    CheckConstraint,
    Constraint,
    ConstraintType,
)


class SQLiteConstraintsTranslator(BaseConstraintsTranslator):
    translation_map = {
        ConstraintType.PRIMARY_KEY: lambda _: "PRIMARY KEY",
        ConstraintType.UNIQUE: lambda _: "UNIQUE",
        ConstraintType.NOT_NULL: lambda _: "NOT NULL",
        ConstraintType.FOREIGN_KEY: lambda foreign_key_info: SQLiteConstraintsTranslator.translate_foreign_key_constraint(
            foreign_key_info
        ),
    }

    @staticmethod
    def translate_foreign_key_constraint(foreign_key_info: FieldInfo) -> str:
        # it should be ensured that this constraint is of type ForeignKeyConstraint
        # constraint = cast(ForeignKeyConstraint, constraint)
        # return (
        #     f"FOREIGN KEY ({', '.join(constraint.column_mapping.keys())}) REFERENCES"
        #     f" {constraint.referenced_table} ({', '.join(constraint.column_mapping.values())})"
        # )

        __import__("ipdb").set_trace()
        referenced_table, referenced_column = foreign_key_info.foreign_key.split(".")

        foreign_key_sql = f"FOREIGN KEY ({foreign_key_info.field_name}) REFERENCES {referenced_table} ({referenced_column})"

        if foreign_key_info.ondelete:
            foreign_key_sql += f" ON DELETE {foreign_key_info.ondelete.upper()}"

        return foreign_key_sql

    @staticmethod
    def translate_check_constraint(constraint: Constraint) -> str:
        # it should be ensured that this constraint is of type CheckConstraint
        constraint = cast(CheckConstraint, constraint)
        return f"CHECK ({constraint.condition})"
