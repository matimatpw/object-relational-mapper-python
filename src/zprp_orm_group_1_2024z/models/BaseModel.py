from typing import ClassVar, Any, Dict, List, Tuple, Type
from pydantic import BaseModel as PydanticBaseModel
from zprp_orm_group_1_2024z.managers.i_base_manager import BaseManagerInterface
from zprp_orm_group_1_2024z.models.Field import FieldInfo


# Metaclass to manage class-level fields (table columns)
class DeclarativeMeta(type):
    subclasses: ClassVar[list] = []
    __tablename__: str = ""

    def __init__(cls, name, bases, namespace):
        super().__init__(name, bases, namespace)

        cls._fields = {}
        for key, value in namespace.items():
            if isinstance(value, FieldInfo):
                value.model = cls
                value.field_name = key
                cls._fields[key] = value

        for field_name, field_value in cls._fields.items():
            setattr(cls, field_name, field_value)

        if name != "BaseModel":
            DeclarativeMeta.subclasses.append(cls)

    def __repr__(cls):
        field_str = ", ".join(f"{k}: {v}" for k, v in cls._fields.items())
        return f"<{cls.__name__}({field_str})>"


class CombinedMeta(type(PydanticBaseModel), DeclarativeMeta):
    pass


class BaseModel(PydanticBaseModel, metaclass=CombinedMeta):
    __tablename__ = ""
    classes: ClassVar[Any] = []

    _fields: ClassVar[Dict[str, Any]] = {}

    def __init__(self, *args: Tuple[Any], **kwargs: Dict[str, Any]):
        """
        Extend Pydantic's BaseModel to support both:
        1. `BaseModel(field1=value1, field2=value2)` (default Pydantic behavior).
        2. `BaseModel(*args)` where args match the field order defined in the model.
        """
        if args and not kwargs:
            field_names = self.__annotations__.keys()
            if len(args) != len(field_names):
                raise ValueError(
                    f"Expected {len(field_names)} arguments, got {len(args)}"
                )
            kwargs = dict(zip(field_names, args))
        
        super().__init__(**kwargs)

    def __repr__(self):
        attrs_format = ", ".join(
            [f"{field}={repr(value)}" for field, value in self.dict().items()]
        )
        return f"<{self.__class__.__name__}: ({attrs_format})>\n"

    def dict(self):
        """Returns the attributes of the object as a dictionary."""
        return {field: getattr(self, field) for field in self.__dict__}

    @classmethod
    def create_tables(cls, engine: BaseManagerInterface):
        for subclass in DeclarativeMeta.subclasses:
            engine.create_table(subclass)

    @classmethod
    def clear_tables(cls, engine: BaseManagerInterface):
        models = [subclass for subclass in DeclarativeMeta.subclasses]
        engine.clear_tables(models)
