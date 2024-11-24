from typing import Any, Optional, Union
from pydantic.fields import FieldInfo as PydanticFieldInfo
from pydantic._internal._repr import Representation

from zprp_orm_group_1_2024z.crud.utils import BinaryExpression

class FieldInfo(PydanticFieldInfo):
    """A class to store extra metadata for the custom Field."""
    def __init__(self, default: Any = None, **kwargs: Any) -> None:
        primary_key = kwargs.pop("primary_key", False)
        foreign_key = kwargs.pop("foreign_key", None)
        ondelete = kwargs.pop("ondelete", None)
        unique = kwargs.pop("unique", False)

        if ondelete is not None:
            if foreign_key is None:
                raise RuntimeError("ondelete can only be used with foreign_key")

        super().__init__(default=default, **kwargs)
        self.model = None
        self.field_name = None
        self.field_alias = None
        self.order = "ASC"
        self.primary_key = primary_key
        self.foreign_key = foreign_key
        self.ondelete = ondelete
        self.unique = unique

    def __eq__(self, other: Any) -> BinaryExpression:
        return BinaryExpression(self, "=", other)

    def __ne__(self, other: Any) -> BinaryExpression:
        return BinaryExpression(self, "!=", other)

    def __gt__(self, other: Any) -> BinaryExpression:
        return BinaryExpression(self, ">", other)

    def __lt__(self, other: Any) -> BinaryExpression:
        return BinaryExpression(self, "<", other)

    def __ge__(self, other: Any) -> BinaryExpression:
        return BinaryExpression(self, ">=", other)

    def __le__(self, other: Any) -> BinaryExpression:
        return BinaryExpression(self, "<=", other)

    def __and__(self, other: Any) -> BinaryExpression:
        print(self, other)
        return BinaryExpression(self, "AND", other)

    def __or__(self, other: Any) -> BinaryExpression:
        return BinaryExpression(self, "OR", other)

    def like(self, pattern: str) -> BinaryExpression:
        return BinaryExpression(self, "LIKE", f"'{pattern}'")

    def asc(self):
        self.order = "ASC"
        return self

    def desc(self):
        self.order = "DESC"
        return self

    #TODO implement __repr__


class RelationshipInfo(Representation):
    def __init__(
        self,
        *,
        back_populates: Optional[str] = None,
        cascade_delete: Optional[bool] = False,
        link_model: Optional[Any] = None
    ) -> None:
        self.back_populates = back_populates
        self.cascade_delete = cascade_delete
        self.link_model = link_model


def Field(
    default: Any = None,
    *,
    primary_key: Union[bool, None] = None,
    foreign_key: Any = None,
    unique: Union[bool, None] = None,
    ondelete: Union[str, None] = None
) -> Any:
    field_info = FieldInfo(
        default,
        primary_key=primary_key,
        foreign_key=foreign_key,
        unique=unique,
        ondelete=ondelete)
    return field_info



def Relationship(
    *,
    back_populates: Optional[str] = None,
    cascade_delete: Optional[bool] = False,
    link_model: Optional[Any] = None
) -> Any:
    relationship_info = RelationshipInfo(
        back_populates=back_populates,
        cascade_delete=cascade_delete,
        link_model=link_model
    )
    return relationship_info
