from typing import ClassVar, Any, Dict, List, Tuple, Type
from pydantic import BaseModel as PydanticBaseModel
from zprp_orm_group_1_2024z.managers.i_base_manager import BaseManagerInterface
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

    def __init__(self, *args: Tuple[Any], **kwargs: Dict[str, Any]):
        """
        Extend Pydantic's BaseModel to support both:
        1. `BaseModel(field1=value1, field2=value2)` (default Pydantic behavior).
        2. `BaseModel(*args)` where args match the field order defined in the model.
        """
        if args and not kwargs:
            # Get field names from the model's schema
            field_names = self.__annotations__.keys()
            if len(args) != len(field_names):
                raise ValueError(
                    f"Expected {len(field_names)} arguments, got {len(args)}"
                )
            # Create kwargs from args by zipping field names and argument values
            kwargs = dict(zip(field_names, args))

        # Call Pydantic's default constructor with the combined kwargs
        super().__init__(**kwargs)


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
            engine.create_table(subclass)
