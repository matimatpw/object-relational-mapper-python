from zprp_orm_group_1_2024z.migrations.core.generators.interface import Translator
from zprp_orm_group_1_2024z.migrations.core.generators.sqlite3.columns import (
    Sqlite3ColumnTranslator,
)


class SQLite3Translator(Translator):
    """Class reponsible for translating operation objects to SQLite3 SQL strings"""

    ColumnTranslator = Sqlite3ColumnTranslator

    # @staticmethod
    # def get_column_operation_converter() -> type[BaseColumnTranslator]:
    #     return Sqlite3ColumnTranslator
