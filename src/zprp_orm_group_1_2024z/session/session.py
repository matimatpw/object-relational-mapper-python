from typing import Union
from zprp_orm_group_1_2024z.managers.i_base_manager import BaseManagerInterface
from zprp_orm_group_1_2024z.managers.manager_type import ManagerType
from zprp_orm_group_1_2024z.models.BaseModel import BaseModel


class Session:
    def __init__(self, engine: BaseManagerInterface):
        self.engine = engine
        self.connection = None

    def __enter__(self):
        if self.engine.connection is None:
            raise ValueError(
                "use set_connection() on eninge first in order to use Session"
            )
        self.connection = self.engine.connection
        self._start_transaction()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        try:
            if exc_type is None:
                self.connection.commit()
            else:
                self.connection.rollback()
        finally:
            pass

    def insert(self, model_instance):
        self.engine.insert(model_instance)

    def select(self, model: BaseModel):
        return self.engine.select(model)

    def delete(self, model_instances: Union[BaseModel, list[BaseModel]], obj_ids: Union[int, list[int]] = None):
        if isinstance(model_instances, list):
            return self.engine.delete_all(model_instances, obj_ids)
        return self.engine.delete_one(model_instances, obj_ids)

    def update(self, model: BaseModel):
        return self.engine.update(model)

    def exec(self, statement):
        """
        Execute given statement.
        """
        return self.engine.exec(statement)

    def commit(self):
        """
        Explicitly commit the current transaction.
        """
        if self.connection is None:
            raise ValueError("No active connection to commit.")
        self.connection.commit()
        self.connection.cursor().execute("BEGIN")

    def get_tables(self):
        return self.engine.get_tables()

    def rollback(self):
        """
        Explicitly rollback the current transaction.
        """
        if self.connection is None:
            raise ValueError("No active connection to rollback.")
        self.connection.rollback()
        self.connection.cursor().execute("BEGIN")

    def _start_transaction(self):
        """
        Starts a transaction explicitly for PostgreSQL. SQLite3 handles this automatically.
        """
        self.connection.cursor().execute("BEGIN")
