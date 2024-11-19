from typing import ClassVar, Any, List, Type
from pydantic import BaseModel as PydanticBaseModel
from zprp_orm_group_1_2024z.managers.BaseManager import BaseManager
from zprp_orm_group_1_2024z.managers.i_base_manager import BaseManagerInterface
from zprp_orm_group_1_2024z.managers.sqlite_manager import SQLiteBaseManager
from zprp_orm_group_1_2024z.models.MetaModel import MetaModel


class BaseModelMeta(type):
    subclasses: List[Type["BaseModel"]] = []

    def __init__(cls, name, bases, namespace):
        super().__init__(name, bases, namespace)
        if name != "BaseModel":
            BaseModelMeta.subclasses.append(cls)


class CombinedMeta(type(PydanticBaseModel), BaseModelMeta):
    pass


class BaseModel(PydanticBaseModel, metaclass=CombinedMeta):
    __tablename__ = ""
    classes: ClassVar[Any] = [MetaModel]

    def __repr__(self):
        attrs_format = ", ".join(
            [f"{field}={repr(value)}" for field, value in self.dict().items()]
        )
        return f"<{self.__class__.__name__}: ({attrs_format})>\n"

    def dict(self):
        """Returns the attributes of the object as a dictionary."""
        # Return the instance's attributes as a dictionary
        return {field: getattr(self, field) for field in self.__dict__}

    @classmethod
    def create_tables(cls, engine: BaseManagerInterface):
        for subclass in BaseModelMeta.subclasses:
            print(f'SUBCLASS= {subclass}')
            engine.create_table(subclass)
