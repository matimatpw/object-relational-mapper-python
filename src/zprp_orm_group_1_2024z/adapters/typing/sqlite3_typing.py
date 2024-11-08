from typing import Literal

from zprp_orm_group_1_2024z.adapters.base_adapter import BaseColumn, BaseTable


class SQLite3Typing:
    """
    Class defining the typing for SQLite3 database objects
    """

    DataTypes = Literal["TEXT", "INTEGER", "REAL", "BLOB", "NULL", "TIMESTAMP"]
    Column = BaseColumn[DataTypes]
    Table = BaseTable[Column]
    tables: list[Table] = []  # NOTE: ??? i dont know why
