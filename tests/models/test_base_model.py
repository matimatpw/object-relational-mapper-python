import pytest

from zprp_orm_group_1_2024z.models.BaseModel import BaseModel, DeclarativeMeta
from zprp_orm_group_1_2024z.models.Field import Field


def test_subclass_registration():
    """
    Test if class that inherits from BaseModel is being added into BaseModelMeta.subclasses
    """
    temp_subclasses = DeclarativeMeta.subclasses
    DeclarativeMeta.subclasses = []

    class A(BaseModel):
        pass

    assert (
        A in DeclarativeMeta.subclasses
    ), "Class A should be registered in BaseModelMeta.subclasses"
    assert (
        len(DeclarativeMeta.subclasses) == 1
    ), "There should be exactly 1 subclass registered"

    class B(BaseModel):
        pass

    assert (
        B in DeclarativeMeta.subclasses
    ), "Class B should be registered in BaseModelMeta.subclasses"
    assert (
        len(DeclarativeMeta.subclasses) == 2
    ), "There should be exactly 2 subclasses registered"

    DeclarativeMeta.subclasses = temp_subclasses
