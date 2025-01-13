from zprp_orm_group_1_2024z.managers.i_base_manager import BaseManagerInterface
from zprp_orm_group_1_2024z.managers.sqlite.sqlite_manager import SQLiteManager
from zprp_orm_group_1_2024z.managers.postgres.postgresql_manager import (
    PostgreSQLManager,
)
from zprp_orm_group_1_2024z.managers.mysql.mysql_manager import MySQLManager
from zprp_orm_group_1_2024z.managers.manager_type import ManagerType


manager_classes = {
    ManagerType.SQLITE.name: SQLiteManager,
    ManagerType.POSTGRESQL.name: PostgreSQLManager,
    ManagerType.MYSQL.name: MySQLManager,
}


def create_engine(database_type: str, *args) -> BaseManagerInterface:
    if (manager_class := manager_classes.get(database_type)) is None:
        raise ValueError(f"Unsupported database type: {database_type}")
    engine: BaseManagerInterface = manager_class()
    engine.set_connection(args[0])
    return engine
