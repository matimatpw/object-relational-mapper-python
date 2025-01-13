from datetime import datetime
from zprp_orm_group_1_2024z.models.BaseModel import BaseModel
from zprp_orm_group_1_2024z.models.Field import Field


class MigrationLogModel(BaseModel):
    __tablename__ = "migration_log"

    id: int = Field(primary_key=True)
    migration_name: str = Field(unique=True, nullable=False)
    applied_at: datetime = Field(nullable=False)
