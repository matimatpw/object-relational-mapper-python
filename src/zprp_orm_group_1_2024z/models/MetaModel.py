from zprp_orm_group_1_2024z.managers.BaseManager import BaseManager

class MetaModel(type):
    manager_class = BaseManager

    def _get_manager(cls):
        return cls.manager_class(model=cls)

    @property
    def objects(cls):
        return cls._get_manager()