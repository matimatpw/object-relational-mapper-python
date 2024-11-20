from pydantic import BaseModel
from zprp_orm_group_1_2024z.managers.i_base_manager import BaseManagerInterface
from zprp_orm_group_1_2024z.managers.manager_type import ManagerType


class Session:
    def __init__(self, engine: BaseManagerInterface):
        self.engine = engine
        self.connection = None
        self.pending_objects = []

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
        self.connection.begin()

    def rollback(self):
        """
        Explicitly rollback the current transaction.
        """
        if self.connection is None:
            raise ValueError("No active connection to rollback.")
        self.connection.rollback()
        self.connection.begin()


    def _start_transaction(self):
        """
        Starts a transaction explicitly for PostgreSQL. SQLite3 handles this automatically.
        """
        if self.engine.manager_type == ManagerType.POSTGRESQL:
            self.connection.cursor().execute("BEGIN")  # PostgreSQL explicit transaction start
