from zprp_orm_group_1_2024z.migrations.core.generators.interfaces import BaseConstraintsTranslator
from zprp_orm_group_1_2024z.migrations.core.operations.constraint_operation import (
    ConstraintType
)
from zprp_orm_group_1_2024z.models.Field import FieldInfo

class MySQLConstraintsTranslator(BaseConstraintsTranslator):
    translation_map = {
        ConstraintType.PRIMARY_KEY: lambda _: "PRIMARY KEY",
        ConstraintType.UNIQUE: lambda _: "UNIQUE",
        ConstraintType.NOT_NULL: lambda _: "NOT NULL",
        ConstraintType.FOREIGN_KEY: lambda constraint: MySQLConstraintsTranslator.translate_foreign_key_constraint(constraint),
    }

    @staticmethod
    def translate_foreign_key_constraint(field_info: FieldInfo) -> str:
        """
        Translates a foreign key constraint into MySQL syntax.
        Takes the foreign key information (in the form of a string such as "referenced_table.referenced_column")
        and returns the appropriate SQL string.
        """
        referenced_table, referenced_column = field_info.foreign_key.split(".")

        foreign_key_sql = f"FOREIGN KEY (`{field_info.field_name}`) REFERENCES `{referenced_table}` (`{referenced_column}`)"

        if field_info.ondelete:
            foreign_key_sql += f" ON DELETE {field_info.ondelete.upper()}"

        return foreign_key_sql
