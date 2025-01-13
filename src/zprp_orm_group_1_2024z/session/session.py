from typing import Union
from zprp_orm_group_1_2024z.crud.select import Select
from zprp_orm_group_1_2024z.managers.i_base_manager import BaseManagerInterface
from zprp_orm_group_1_2024z.models.BaseModel import BaseModel
from zprp_orm_group_1_2024z.models.Field import RelationshipInfo


class Session:

    def __init__(self, engine: BaseManagerInterface):
        self.engine = engine
        self.connection = None

        self._identy_map = []

    def __enter__(self):
        if self.engine.connection is None:
            raise ValueError(
                "use set_connection() on eninge first in order to use Session"
            )
        self.connection = self.engine.connection
        self._start_transaction()
        return self

    def _remove_conn_from_identies(self):
        for identy in self._identy_map:
            if getattr(identy, "_sa_conn", None) is not None:
                delattr(identy, "_sa_conn")

    def __exit__(self, exc_type, exc_val, exc_tb):
        try:
            if exc_type is None:
                self.connection.commit()
            else:
                self.connection.rollback()
        finally:
            self._remove_conn_from_identies()
            pass

    def insert(self, model_instance):
        """
        Insert the model instance, resolving relationships recursively
        and delegating actual insertion to the engine.
        """

        self._identy_map.append(model_instance)
        model_instance._sa_conn = self

        relationships = model_instance.relationship_fields()

        for relationship_name, _ in relationships.items():
            relation_value = getattr(model_instance, relationship_name, None)
            if (
                not isinstance(relation_value, RelationshipInfo)
                and relation_value.id is None
            ):
                insertion_result = self.insert(relation_value)

                related_field_name = f"{relationship_name}_id"
                related_id = dict(insertion_result).get("id")
                setattr(model_instance, related_field_name, related_id)

        inserted_instance = self.engine.insert(model_instance)

        self._clear_instance_attributes(model_instance)

        self._refresh_instance_with_db_data(model_instance, inserted_instance)

        model_instance._sa_conn = self

        return model_instance

    def _clear_instance_attributes(self, model_instance):
        model_instance.__dict__.clear()

    def _refresh_instance_with_db_data(self, model_instance, db_instance):
        for field_name, value in dict(db_instance).items():
            setattr(model_instance, field_name, value)

    def select(self, model: BaseModel):
        return self.engine.select(model)

    def delete(self, model_instance: BaseModel, obj_id: int = None):
        if isinstance(model_instance, BaseModel) and obj_id:
            return self.engine.delete_one(model_instance, obj_id)
        return self.engine.delete_all(model_instance)

    def update(
        self, model_or_instance: BaseModel, dictionary: dict = None, obj_id: int = None
    ):
        if dictionary:
            model_data = {name: value for name, value in dictionary.items()}
            model = model_or_instance(**model_data)
        else:
            model = model_or_instance
        return self.engine.update(model, obj_id)

    def exec(self, statement: Union[Select, str]):
        """
        Execute given SQL statement.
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
