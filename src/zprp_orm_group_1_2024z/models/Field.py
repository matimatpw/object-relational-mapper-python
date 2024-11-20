from types import NoneType
from typing import Any, Optional, Union
from pydantic.fields import FieldInfo as PydanticFieldInfo

class FieldInfo(PydanticFieldInfo):
    """A class to store extra metadata for the custom Field."""
    def __init__(self, default: Any = None, **kwargs: Any) -> None:
        primary_key = kwargs.pop("primary_key", False)
        nullable = kwargs.pop("nullable", False)
        foreign_key = kwargs.pop("foreign_key", None)
        ondelete = kwargs.pop("ondelete", None)
        unique = kwargs.pop("unique", False)

        if ondelete is not None:
            if foreign_key is None:
                raise RuntimeError("ondelete can only be used with foreign_key")

        super().__init__(default=default, **kwargs)
        self.primary_key = primary_key
        self.nullable = nullable
        self.foreign_key = foreign_key
        self.ondelete = ondelete
        self.unique = unique


class RelationshipInfo:
    def __init__(self) -> NoneType:
        pass


def Field(
    default: Any = None,
    *,
    primary_key: Union[bool, NoneType] = None,
    foreign_key: Any = None,
    nullable: Union[bool, NoneType] = None,
    unique: Union[bool, NoneType] = None,
    ondelete: Union[str, None] = None
) -> Any:
    field_info = FieldInfo(
        default,
        primary_key=primary_key,
        foreign_key=foreign_key,
        nullable=nullable,
        unique=unique,
        ondelete=ondelete)
    return field_info



def Relationship(

) -> Any:
    pass