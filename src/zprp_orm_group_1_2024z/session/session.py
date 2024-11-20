from zprp_orm_group_1_2024z.crud.select_builder import SelectBuilder
from zprp_orm_group_1_2024z.managers.i_base_manager import BaseManagerInterface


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
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        # if exc_type is None:
        #     self.engine.connection.commit()
        # else:
        #     self.connection.rollback()
        # self.connection.close()
        pass

    def insert(self, model_instance):
        self.engine.insert(model_instance)

    def exec(self, statement):
        return self.engine.exec(statement)
