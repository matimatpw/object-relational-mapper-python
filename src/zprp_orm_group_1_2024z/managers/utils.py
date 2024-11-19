from zprp_orm_group_1_2024z.managers.i_base_manager import BaseManagerInterface
from zprp_orm_group_1_2024z.managers.sqlite_manager import SQLiteManager
from zprp_orm_group_1_2024z.managers.postgresql_manager import PostgreSQLManager
from zprp_orm_group_1_2024z.managers.manager_type import ManagerType
from zprp_orm_group_1_2024z.managers.mysql_manager import MySQLManager

def create_engine(database_type: str, *args, **kwargs) -> BaseManagerInterface:
    engine = None
    if database_type == ManagerType.SQLITE.name:
        engine = SQLiteManager()
        engine.set_connection(args[0])
    if database_type == ManagerType.POSTGRESQL.name:
        engine = PostgreSQLManager()
        engine.set_connection(args[0])
    if database_type == ManagerType.MYSQL.name:
        engine = MySQLManager()
        engine.set_connection(args[0])
    return engine

