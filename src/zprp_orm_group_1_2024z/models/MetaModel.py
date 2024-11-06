from zprp_orm_group_1_2024z.managers.BaseManager import BaseManager


class MetaModel(type):

    def __new__(cls, name, bases, dct):
        model_class = super().__new__(cls, name, bases, dct)
        if 'table_name' in dct and dct['table_name']:
            model_class.objects = dct.get('manager_class', BaseManager)(model_class)
        return model_class