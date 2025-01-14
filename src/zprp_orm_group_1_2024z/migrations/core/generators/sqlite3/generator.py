from zprp_orm_group_1_2024z.migrations.core.generators.interfaces import Translator
from zprp_orm_group_1_2024z.migrations.core.generators.sqlite3.columns import (
    SQLiteColumnTranslator,
)
from zprp_orm_group_1_2024z.migrations.core.generators.sqlite3.constraints import (
    SQLiteConstraintsTranslator,
)
from zprp_orm_group_1_2024z.migrations.core.generators.sqlite3.tables import (
    SQLiteTableTranslator,
)

# class SQLiteGenerator(Translator):
#     """Class responsible for generating raw SQLite strings based on operation objects"""


class SQLiteGenerator(Translator):
    """Class reponsible for generating raw SQLite3 strings based on operation objects"""

    ColumnTranslator = SQLiteColumnTranslator
    ConstraintTranslator = SQLiteConstraintsTranslator
    TableTranslator = SQLiteTableTranslator
