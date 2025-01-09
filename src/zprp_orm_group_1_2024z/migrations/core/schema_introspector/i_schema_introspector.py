

from abc import ABC, abstractmethod

from zprp_orm_group_1_2024z.managers.i_base_manager import BaseManagerInterface
from zprp_orm_group_1_2024z.models.BaseModel import BaseModel


class SchemaIntrospectorInterface(ABC):
    engine: BaseManagerInterface = None

    @abstractmethod
    def compare_models(self, new_models: list[BaseModel]):
        pass