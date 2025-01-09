from zprp_orm_group_1_2024z.migrations.core.generators.interfaces import Translator
from zprp_orm_group_1_2024z.migrations.core.generators.sqlite3.columns import (
    Sqlite3ColumnTranslator,
)


class SQLite3Generator(Translator):
    """Class reponsible for generating raw SQLite3 strings based on operation objects"""

    ColumnTranslator = Sqlite3ColumnTranslator

    # @staticmethod
    # def get_column_operation_converter() -> type[BaseColumnTranslator]:
    # return Sqlite3ColumnTranslator
