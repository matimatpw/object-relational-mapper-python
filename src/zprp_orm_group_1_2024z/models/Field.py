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

    # TODO implement __repr__


# class RelationshipDescriptor:
#     def __get__(self, instance, owner):
#         if instance is None:
#             return self  # Accessing at the class level
#
#         # Check if the value is already loaded
#         value = instance.__dict__.get(self.attribute_name)
#         if value is not None:
#             return value
#
#         # Check if instance is bound to a session
#         session = getattr(instance, "_sa_conn", None)
#         if not session:
#             raise ValueError(
#                 f"Cannot lazy-load {self.attribute_name}; no session is bound."
#             )
#
#         # Perform lazy-loading from the database
#         related_model = self.relationship_info.related_model
#         related_table = related_model.__table__  # Assuming SQLModel-like table access
#
#         # Query the database to load the related object
#         result = (
#             session.query(related_model).filter_by(id=instance.team_id).one_or_none()
#         )
#         if result:
#             # Cache the result
#             instance.__dict__[self.attribute_name] = result
#             return result
#         return None
#
#     def __set__(self, instance, value):
#         # Set the relationship
#         instance.__dict__[self.attribute_name] = value
#         if self.relationship_info.back_populates:
#             # Set back_populates on the related object
#             setattr(value, self.relationship_info.back_populates, instance)


class RelationshipInfo(Representation):
    def __init__(
        self,
        *,
        back_populates: Optional[str] = None,
        cascade_delete: Optional[bool] = False,
        link_model: Optional[Any] = None,
    ) -> None:
        self.back_populates = back_populates
        self.cascade_delete = cascade_delete
        self.link_model = link_model

    def __get__(self, instance, owner):
        if instance is None:
            return self

        if (session := instance._sa_conn) is None:
            raise ValueError(
                "Cannot lazy load data, make sure you do this inside session context"
            )

        relationship_field = self.back_populates
        related_model_class = owner.__annotations__.get(relationship_field, None)
        if not related_model_class:
            raise ValueError(
                f"Could not resolve the related model for {relationship_field}."
            )

        foreign_key_field = f"{relationship_field}_id"  # Assuming the foreign key is named like `team_id`
        foreign_key_value = getattr(instance, foreign_key_field)

        query = select(related_model_class).where(
            related_model_class.id == foreign_key_value
        )

        related_instance = session.exec(query)
        return related_instance


def Field(
    default: Any = None,
    *,
    primary_key: Union[bool, None] = None,
    foreign_key: Any = None,
    unique: Union[bool, None] = None,
    ondelete: Union[str, None] = None,
) -> Any:
    field_info = FieldInfo(
        default,
        primary_key=primary_key,
        foreign_key=foreign_key,
        unique=unique,
        ondelete=ondelete,
    )
    return field_info


def Relationship(
    *,
    back_populates: Optional[str] = None,
    cascade_delete: Optional[bool] = False,
    link_model: Optional[Any] = None,
) -> Any:
    relationship_info = RelationshipInfo(
        back_populates=back_populates,
        cascade_delete=cascade_delete,
        link_model=link_model,
    )
    return relationship_info
