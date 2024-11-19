from zprp_orm_group_1_2024z.managers.i_base_manager import BaseManagerInterface

class MetaModel(type):
    manager_class = BaseManagerInterface

    def _get_manager(cls):
        return cls.manager_class(model=cls)

    @property
    def objects(cls):
        return cls._get_manager()