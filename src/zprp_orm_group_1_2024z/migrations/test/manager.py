import importlib
import os
from typing import List

from zprp_orm_group_1_2024z.managers.i_base_manager import BaseManagerInterface
from zprp_orm_group_1_2024z.migrations.test.migration_log import MigrationLog
from zprp_orm_group_1_2024z.migrations.test.sql_generator import SQLGenerator
from zprp_orm_group_1_2024z.migrations.test.utils import getMigrationFile


class MigrationManager:
    def __init__(self, engine: BaseManagerInterface):
        self.engine = engine
        self.migration_folder = "migrations"
        MigrationLog.initialize_log_table(engine)

    def apply_migrations(self):
        """
        Apply migration
        """
        applied = set(MigrationLog.get_applied_migrations(self.engine))
        migration_files = self._load_migration_files()

        for migration_file in migration_files:
            if migration_file not in applied:
                module = importlib.import_module(f"{self.migration_folder}.{migration_file[:-3]}")
                migration = module.Migration()
                migration.up(self.engine)
                MigrationLog.record_migration(self.engine, migration_file)
                print(f"Applied migration: {migration_file}")


    def rollback_migration(self, migration_name: str):
        """Rollback migration

        Args:
            migration_name (str): migration name
        """
        applied = MigrationLog.get_applied_migrations(self.engine)
        print(applied)
        if not applied:
            print("No migrations to roll back.")
            return

        migration_to_rollback_to_index: str = applied.index(migration_name)

        for i in range(len(applied) - 1, migration_to_rollback_to_index - 1, -1):
            last_migration = applied[i]
            module = importlib.import_module(f"{self.migration_folder}.{last_migration[:-3]}")
            migration = module.Migration()
            migration.down(self.engine)  # Call the `down` method of the migration
            self.engine.exec(f"DELETE FROM migration_log WHERE migration_name = '{last_migration}';")
            print(f"Rolled back migration: {last_migration}")

        print("Rollback completed.")

    # TODO migration - powinno pozwalac robic rozne zmiany do tabeli np.
    # dodanie kolumny, usuniecie kolumny, modyfikacja kolumny (np. zamiana ze stringa na number, nullable na not nullable itp),
    # dodanie constraintu, usuniecie constraintu i narazie chyba wystarczy
    def generate_migration(self, name, models=None):
        """
        Generate a new migration file with SQL placeholders or content.
        Args:
            name (str): The name of the migration.
            models (Optional[list]): A list of models for generating SQL.
        """
        sequential_number = str(self._get_next_migration_number()).zfill(3)
        filename = f"{sequential_number}_{name}.py"
        path = os.path.join(self.migration_folder, filename)

        os.makedirs(self.migration_folder, exist_ok=True)  # Ensure folder exists

        up_statements = []
        down_statements = []

        for model in models:
            # Generate 'up' SQL (e.g., CREATE TABLE)
            up_statements.append(SQLGenerator.create_table_sql(model))
            # Generate 'down' SQL (e.g., DROP TABLE)
            down_statements.append(f"DROP TABLE IF EXISTS {model.__tablename__};")

        with open(path, "w") as f:
            f.write(getMigrationFile(up_statements, down_statements))

        print(f"Generated migration: {filename}")



    def _load_migration_files(self) -> List[str]:
        if not os.path.exists(self.migration_folder):
            return []
        return sorted(
            [f for f in os.listdir(self.migration_folder) if f.endswith('.py')]
        )

    def _get_next_migration_number(self) -> int:
        """
        Determines the next sequential migration number based on existing files.
        Returns:
            int: The next migration number.
        """
        return (len(self._load_migration_files()) + 1)