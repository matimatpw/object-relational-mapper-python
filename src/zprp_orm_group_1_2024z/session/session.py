from typing import Union
from zprp_orm_group_1_2024z.crud.select import select
from zprp_orm_group_1_2024z.managers.i_base_manager import BaseManagerInterface
from zprp_orm_group_1_2024z.managers.manager_type import ManagerType
from zprp_orm_group_1_2024z.models.BaseModel import BaseModel
from zprp_orm_group_1_2024z.models.Field import RelationshipInfo
from dataclasses import dataclass


class Session:

    def __init__(self, engine: BaseManagerInterface):
        self.engine = engine
        self.connection = None

        # TODO: temp, should implement own container for this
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

        @dataclass
        class RelationshipData:
            def __init__(self, data):
                if not isinstance(data, list):
                    data = [data]
                self.data = data

            def __iter__(self):
                return iter(self.data)

        self._identy_map.append(model_instance)
        model_instance._sa_conn = self

        # get relationships
        relationships = model_instance.relationship_fields()

        # check if instance has an attribute of relationship
        for relationship_name, _ in relationships.items():
            relation_value = getattr(model_instance, relationship_name, None)

            related_data = RelationshipData(relation_value)

            __import__("ipdb").set_trace()
            for item in related_data:
                if not isinstance(item, RelationshipInfo) and item.id is None:
                    insertion_result = self.insert(item)  # recursive insert

                    related_field_name = f"{relationship_name}_id"
                    related_id = dict(insertion_result).get("id")
                    setattr(model_instance, related_field_name, related_id)

        inserted_instance = self.engine.insert(model_instance)

        # clear all model attributes to remove relationship fields
        self._clear_instance_attributes(model_instance)

        # refresh attributes to model_instance from database
        self._refresh_instance_with_db_data(model_instance, inserted_instance)

        model_instance._sa_conn = self

        return model_instance

    def _clear_instance_attributes(self, model_instance):
        model_instance.__dict__.clear()

    def _refresh_instance_with_db_data(self, model_instance, db_instance):
        for field_name, value in dict(db_instance).items():
            setattr(model_instance, field_name, value)

    def refresh(self, model_instance):
        """
        Reload the model instance from the database to get the latest state.
        """
        primary_key = model_instance.__annotations__.get("id")
        if not primary_key:
            raise ValueError("No primary key defined on the model for refresh.")

        model_instance.__dict__.clear()

        # select model from db
        select(model_instance.__class__).where(
            model_instance.__class__.id == primary_key
        )

        # set model attributes from db
        for field_name, value in zip(model_instance.__annotations__.keys(), row):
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
