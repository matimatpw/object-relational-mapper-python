
from zprp_orm_group_1_2024z.models.Field import FieldInfo


class ProjectState:
    models: dict[str, dict[str, FieldInfo]]
    current_migration_number: int

    def __init__(self):
        self.current_migration_number = 0
        self.models = {}