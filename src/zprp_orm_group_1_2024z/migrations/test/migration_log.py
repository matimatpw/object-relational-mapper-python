from typing import List

from zprp_orm_group_1_2024z.managers.i_base_manager import BaseManagerInterface


class MigrationLog:
    @staticmethod
    def initialize_log_table(engine: BaseManagerInterface):
        """Ensure the migration log table exists."""
        engine.exec(
            """
            CREATE TABLE IF NOT EXISTS migration_log (
                id SERIAL PRIMARY KEY,
                migration_name VARCHAR(255) UNIQUE NOT NULL,
                applied_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )

    @staticmethod
    def record_migration(engine: BaseManagerInterface, name: str):
        """Record a migration as applied."""
        engine.exec("INSERT INTO migration_log (migration_name) VALUES (%s);", (name,))

    @staticmethod
    def get_applied_migrations(engine: BaseManagerInterface) -> List[str]:
        """Fetch all applied migrations."""
        result = engine.exec("SELECT migration_name FROM migration_log;")
        return [row['migration_name'] for row in result]