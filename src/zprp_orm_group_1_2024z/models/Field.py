from types import UnionType
from typing import Any, Optional, Union, get_args
from pydantic.fields import FieldInfo as PydanticFieldInfo
from pydantic._internal._repr import Representation
from zprp_orm_group_1_2024z.crud.utils import BinaryExpression


class FieldInfo(PydanticFieldInfo):
    """A class to store extra metadata for the custom Field."""

    def __str__(self) -> str:
        info = {
            "annotation": self.annotation,
            "field_name": self.field_name,
            "primary_key": self.primary_key,
            "foreign_key": self.foreign_key,
            "ondelete": self.ondelete,
            "unique": self.unique,
            "nullable": self.nullable,
        }
        return ", ".join(
            f"{key}={value}" for key, value in info.items() if value is not None
        )

    def __init__(self, default: Any = None, **kwargs: Any) -> None:
        primary_key = kwargs.pop("primary_key", None)
        foreign_key = kwargs.pop("foreign_key", None)
        ondelete = kwargs.pop("ondelete", None)
        unique = kwargs.pop("unique", None)
        nullable = kwargs.pop("nullable", None)
        field_name = kwargs.pop("field_name", None)
        annotation = kwargs.pop("annotation", None)

        if isinstance(annotation, UnionType):
            non_none_types = tuple(
                arg for arg in get_args(annotation) if arg is not type(None)
            )
            annotation = non_none_types[0]

        if ondelete is not None:
            print("ondelete: ", ondelete)
            print("field_name: ", field_name)
            if foreign_key is None:
                print("foreign_key: ", foreign_key)
                raise RuntimeError("ondelete can only be used with foreign_key")

        super().__init__(default=default, annotation=annotation, **kwargs)
        self.model = None
        self.field_name = field_name
        self.field_alias = None
        self.order = "ASC"
        self.primary_key = primary_key
        self.foreign_key = foreign_key
        self.ondelete = ondelete
        self.unique = unique
        self.nullable = nullable if not primary_key else False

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


class RelationshipInfo(Representation):
    def __init__(
        self,
        *,
        back_populates: Optional[str] = None,
        related_model: Optional[Any] = None,
        cascade_delete: Optional[bool] = False,
        link_model: Optional[Any] = None,
    ) -> None:
        self.back_populates = back_populates
        self.related_model = related_model
        self.cascade_delete = cascade_delete
        self.link_model = link_model

    def __get__(self, instance, owner):

        if instance is None:
            return self

        if (session := getattr(instance, "_sa_conn", None)) is None:
            raise ValueError(
                "Cannot lazy load data, make sure you do this inside session context"
            )

        if not self.related_model:
            raise ValueError(
                f"Could not resolve the related model for {self.related_model}."
            )

        foreign_key_field = None
        target_tablename = self.related_model.__tablename__ + ".id"

        for field_name, _ in owner.db_fields().items():
            field_metadata = getattr(owner, field_name, None)
            if field_metadata.foreign_key == target_tablename:
                foreign_key_field = field_name
                break

        if not foreign_key_field:
            raise ValueError(
                f"Could not find a foreign key in {owner.__name__} pointing to {target_tablename}."
            )

        foreign_key_value = getattr(instance, foreign_key_field)

        from zprp_orm_group_1_2024z.crud.select import select

        query = (
            select(self.related_model)
            .where(self.related_model.id == foreign_key_value)
            .fetch_one()
        )

        related_instance = session.exec(query)
        return self.related_model(**related_instance[0])


def Field(
    default: Any = None,
    *,
    primary_key: Union[bool, None] = False,
    foreign_key: Any = None,
    unique: Union[bool, None] = False,
    ondelete: Union[str, None] = None,
    nullable: Union[bool, None] = True,
) -> Any:
    field_info = FieldInfo(
        default,
        primary_key=primary_key,
        foreign_key=foreign_key,
        unique=unique,
        ondelete=ondelete,
        nullable=nullable,
    )
    return field_info


def Relationship(
    *,
    back_populates: Optional[str] = None,
    related_model: Optional[Any] = None,
    cascade_delete: Optional[bool] = False,
    link_model: Optional[Any] = None,
) -> Any:
    relationship_info = RelationshipInfo(
        back_populates=back_populates,
        related_model=related_model,
        cascade_delete=cascade_delete,
        link_model=link_model,
    )
    return relationship_info
