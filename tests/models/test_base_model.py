import pytest

from zprp_orm_group_1_2024z.models.BaseModel import BaseModel, BaseModelMeta
from zprp_orm_group_1_2024z.models.Field import Field


def test_subclass_registration():
    """
    Test if class that inherits from BaseModel is being added into BaseModelMeta.subclasses
    """
    temp_subclasses = BaseModelMeta.subclasses
    BaseModelMeta.subclasses = []
    class A(BaseModel):
        pass

    assert (
        A in BaseModelMeta.subclasses
    ), "Class A should be registered in BaseModelMeta.subclasses"
    assert (
        len(BaseModelMeta.subclasses) == 1
    ), "There should be exactly 1 subclass registered"

    class B(BaseModel):
        pass

    assert (
        B in BaseModelMeta.subclasses
    ), "Class B should be registered in BaseModelMeta.subclasses"
    assert (
        len(BaseModelMeta.subclasses) == 2
    ), "There should be exactly 2 subclasses registered"
    
    BaseModelMeta.subclasses = temp_subclasses
