from datetime import datetime
import importlib
import os
from typing import List

from zprp_orm_group_1_2024z.managers.i_base_manager import BaseManagerInterface
from zprp_orm_group_1_2024z.migrations.test.migration_log import MigrationLog
from zprp_orm_group_1_2024z.migrations.test.sql_generator import SQLGenerator


class MigrationManager:
    def __init__(self, engine: BaseManagerInterface):
        self.engine = engine
        self.migration_folder = "migrations"
        MigrationLog.initialize_log_table(engine)

    def _load_migration_files(self) -> List[str]:
        return sorted(
            [f for f in os.listdir(self.migration_folder) if f.endswith('.py')]
        )

    def apply_migrations(self):
        applied = set(MigrationLog.get_applied_migrations(self.engine))
        migration_files = self._load_migration_files()

        for migration_file in migration_files:
            if migration_file not in applied:
                module = importlib.import_module(f"{self.migration_folder}.{migration_file[:-3]}")
                migration = module.Migration()
                migration.up(self.engine)
                MigrationLog.record_migration(self.engine, migration_file)
                print(f"Applied migration: {migration_file}")

    def rollback_migration(self):
        applied = MigrationLog.get_applied_migrations(self.engine)
        if not applied:
            print("No migrations to roll back.")
            return

        last_migration = applied[-1]
        module = importlib.import_module(f"{self.migration_folder}.{last_migration[:-3]}")
        migration = module.Migration()
        migration.down(self.engine)
        self.engine.execute("DELETE FROM migration_log WHERE migration_name = %s;", (last_migration,))
        print(f"Rolled back migration: {last_migration}")

    def generate_migration(self, name, models=None):
        """
        Generate a new migration file with SQL placeholders or content.
        Args:
            name (str): The name of the migration.
            models (Optional[list]): A list of models for generating SQL.
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{timestamp}_{name}.py"
        path = os.path.join(self.migration_folder, filename)

        os.makedirs(self.migration_folder, exist_ok=True)  # Ensure folder exists

        up_statements = []
        down_statements = []

        if models:
            for model in models:
                # Generate 'up' SQL (e.g., CREATE TABLE)
                up_statements.append(SQLGenerator.create_table_sql(model))
                # Generate 'down' SQL (e.g., DROP TABLE)
                down_statements.append(f"DROP TABLE IF EXISTS {model.__tablename__};")
        else:
            # Placeholder for migrations without specified models
            up_statements.append("-- TODO: Add SQL for creating/updating the schema")
            down_statements.append("-- TODO: Add SQL for rolling back the schema")

        with open(path, "w") as f:
            f.write(f"""
from base_migration import BaseMigration

class Migration(BaseMigration):
    def up(self, engine):
        sql_statements = {repr(up_statements)}
        for statement in sql_statements:
            engine.execute(statement)

    def down(self, engine):
        sql_statements = {repr(down_statements)}
        for statement in sql_statements:
            engine.execute(statement)
""")

        print(f"Generated migration: {filename}")