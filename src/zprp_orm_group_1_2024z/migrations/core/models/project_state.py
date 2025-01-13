from zprp_orm_group_1_2024z.models.Field import FieldInfo


class ProjectState:
    models: dict[str, dict[str, FieldInfo]]

    def __init__(self):
        self.models = {}
