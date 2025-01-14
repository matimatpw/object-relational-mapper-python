from zprp_orm_group_1_2024z.migrations.core.generators.interfaces import Translator
from zprp_orm_group_1_2024z.migrations.core.generators.mysql.columns import MySQLColumnTranslator

from zprp_orm_group_1_2024z.migrations.core.generators.mysql.constraints import (
    MySQLConstraintsTranslator,
)

from zprp_orm_group_1_2024z.migrations.core.generators.mysql.tables import (
    MySQLTableTranslator,
)

class MySQLGenerator(Translator):
    """Class responsible for generating raw PostgreSQL strings based on operation objects"""

    ColumnTranslator = MySQLColumnTranslator
    ConstraintTranslator = MySQLConstraintsTranslator
    TableTranslator = MySQLTableTranslator

