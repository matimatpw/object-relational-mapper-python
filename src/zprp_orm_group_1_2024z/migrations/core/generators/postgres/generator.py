from zprp_orm_group_1_2024z.migrations.core.generators.interfaces import Translator
from zprp_orm_group_1_2024z.migrations.core.generators.postgres.columns import (
    PostgresColumnTranslator,
)
from zprp_orm_group_1_2024z.migrations.core.generators.postgres.constraints import (
    PostgresConstraintsTranslator,
)

from zprp_orm_group_1_2024z.migrations.core.generators.postgres.tables import (
    PostgreSQLTableTranslator,
)


class PostgresGenerator(Translator):
    """Class responsible for generating raw PostgreSQL strings based on operation objects"""

    ColumnTranslator = PostgresColumnTranslator
    ConstraintTranslator = PostgresConstraintsTranslator
    TableTranslator = PostgreSQLTableTranslator

    # @staticmethod
    # def get_column_operation_converter() -> type[BaseColumnTranslator]:
    #     return PostgresColumnTranslator
