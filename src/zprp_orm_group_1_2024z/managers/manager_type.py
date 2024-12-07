from enum import Enum


class ManagerType(Enum):
    SQLITE = ("SQLITE",)
    POSTGRESQL = ("POSTGRESQL",)
    MYSQL = "MYSQL"
