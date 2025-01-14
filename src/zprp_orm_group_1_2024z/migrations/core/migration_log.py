from typing import List

from zprp_orm_group_1_2024z.managers.i_base_manager import BaseManagerInterface
from zprp_orm_group_1_2024z.crud.select import select, Select
from zprp_orm_group_1_2024z.migrations.core.models.migration_model import (
    MigrationLogModel,
)
from datetime import datetime
import logging

class MigrationLog:

    @staticmethod
    def initialize_log_table(engine: BaseManagerInterface):
        """Ensure the migration log table exists."""
        engine.create_table(MigrationLogModel)

    @staticmethod
    def record_migration(engine: BaseManagerInterface, name: str):
        """Record a migration as applied."""
        logging.info(f"{__name__.split('.')[-1]}:Recording migration {name} as applied.")
        migration_log = MigrationLogModel(
            migration_name=name, applied_at=datetime.now()
        )
        engine.insert(migration_log)

    @staticmethod
    def get_applied_migrations(engine: BaseManagerInterface) -> List[str]:
        """Fetch all applied migrations."""
        select_statement: Select = select(MigrationLogModel).fetch_all()
        result = engine.exec(select_statement)
        return [row["migration_name"] for row in result]
