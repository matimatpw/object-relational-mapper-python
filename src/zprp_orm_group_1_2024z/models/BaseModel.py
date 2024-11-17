from typing import ClassVar
from pydantic import BaseModel as PydanticBaseModel
from zprp_orm_group_1_2024z.managers.BaseManager import BaseManager
from zprp_orm_group_1_2024z.models.MetaModel import MetaModel

class CombinedMeta(type(PydanticBaseModel), MetaModel):
    pass

class BaseModel(PydanticBaseModel, metaclass=CombinedMeta):
    __tablename__ = ""

   
    def __repr__(self):
        attrs_format = ", ".join([f"{field}={repr(value)}" for field, value in self.dict().items()])
        return f"<{self.__class__.__name__}: ({attrs_format})>\n"

    def dict(self):
        """Returns the attributes of the object as a dictionary."""
        # Return the instance's attributes as a dictionary
        return {field: getattr(self, field) for field in self.__dict__}
    
