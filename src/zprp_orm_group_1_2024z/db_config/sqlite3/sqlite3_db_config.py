from zprp_orm_group_1_2024z.db_config.base_db_config import BaseDbConfig
import os


class SQLite3DbConfig(BaseDbConfig):
    """
    Configuration class for SQLite3 database.
    """

    database_provider = "sqlite3"

    def __init__(self, db_path: str) -> None:
        self.__db_path = os.path.abspath(db_path)

    @property
    def db_path(self) -> str:
        return self.__db_path
