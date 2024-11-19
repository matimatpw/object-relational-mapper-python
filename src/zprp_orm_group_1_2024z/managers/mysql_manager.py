import psycopg2
from typing import List, Type, Dict, Any, Optional, TypeVar, Generic
from zprp_orm_group_1_2024z.managers.i_base_manager import BaseManagerInterface
from zprp_orm_group_1_2024z.models.BaseModel import BaseModel

T = TypeVar("T", bound=BaseModel)

class MySQLManager(Generic[T], BaseManagerInterface):
    connection = None

    def __init__(self):
        pass

    @classmethod
    def set_connection(cls, database_settings: dict):
        pass