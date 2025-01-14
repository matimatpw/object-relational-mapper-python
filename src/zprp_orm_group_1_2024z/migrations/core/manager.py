import os
from time import sleep
from typing import List
from pydoc import importfile

from zprp_orm_group_1_2024z.migrations.core.introspectors.migration_introspector import (
    MigrationIntrospector,
)
from zprp_orm_group_1_2024z.migrations.core.introspectors.schema_introspector import (
    SchemaIntrospector,
)
from zprp_orm_group_1_2024z.migrations.core.models.project_state import ProjectState
from zprp_orm_group_1_2024z.models.BaseModel import BaseModel
from zprp_orm_group_1_2024z.managers.i_base_manager import BaseManagerInterface
from zprp_orm_group_1_2024z.migrations.core.models.migration_model import (
    MigrationLogModel,
)
from zprp_orm_group_1_2024z.migrations.core.migration_log import MigrationLog
from zprp_orm_group_1_2024z.migrations.core.migration_generation import (
    MigrationGenerator,
)
from zprp_orm_group_1_2024z.migrations.core.models.base_migration import BaseMigration


class MigrationManager:
    def __init__(self, engine: BaseManagerInterface, migration_folder_name: str):
        self.engine = engine
        self.migration_folder = migration_folder_name
        self.migration_introspector = MigrationIntrospector(migration_folder_name)
        self.migration_generator = MigrationGenerator()
        self.schema_introspector = SchemaIntrospector()
        MigrationLog.initialize_log_table(engine)

    def apply_migrations(self):
        """
        Apply migration
        """
        applied = set(MigrationLog.get_applied_migrations(self.engine))
        migration_files = self._load_migration_files()

        for migration_file in migration_files:
            if migration_file not in applied:
                print(f"Now Applying migration: {migration_file}")
                module = importfile(f"{self.migration_folder}/{migration_file}.py")
                migration: BaseMigration = module.Migration()
                migration.up(self.engine)
                MigrationLog.record_migration(self.engine, migration_file)
                print(f"Applied migration: {migration_file}")


    def rollback_migration(self, migration_number: int = None):
        """Rollback migration

        Args:
            migration_name (str): migration name
        """
        applied = MigrationLog.get_applied_migrations(self.engine)
        migration_to_rollback_to_index = (
            next(
                (
                    i
                    for i, s in enumerate(applied)
                    if s.startswith(str(migration_number).zfill(3))
                ),
                -1,
            )
            if migration_number
            else len(applied) - 1
        )

        if not applied or migration_to_rollback_to_index >= len(applied):
            print("No migrations to roll back.")
            return

        for i in range(len(applied) - 1, migration_to_rollback_to_index - 1, -1):
            last_migration = applied[i]
            module = importfile(f"{self.migration_folder}/{last_migration}.py")
            migration: BaseMigration = module.Migration()
            migration.down(self.engine)
            migration_model: MigrationLogModel = MigrationLogModel(
                migration_name=last_migration
            )
            
            self.engine.delete_one(
                migration_model, obj_field="migration_name", obj_value=last_migration
            )
            print(f"Rolled back migration: {last_migration}")

        print("Rollback completed.")

    def generate_migration(
        self, migration_name: str, new_models: list[BaseModel] = None
    ):
        """
        Generate a new migration file with SQL placeholders or content.
        Args:
            name (str): The name of the migration.
            models (Optional[list]): A list of models for generating SQL.
        """
        new_models = [
            model for model in new_models if model.__tablename__ != "migration_log"
        ]

        if self.if_migration_file_with_same_name_exists(migration_name):
            print(f"Migration {migration_name} already exists")
            return

        sequential_number = str(self._get_next_migration_number()).zfill(3)
        filename = f"{sequential_number}_{migration_name}.py"
        path = os.path.join(self.migration_folder, filename)
        os.makedirs(self.migration_folder, exist_ok=True)

        project_state: ProjectState = (
            self.migration_introspector.get_project_state_schema(
                self._load_migration_files()
            )
        )
        operations_up, operations_down = self.schema_introspector.get_operations(
            project_state, new_models
        )

        migration_file: str = self.migration_generator.generate_migration_file(
            operations_up, operations_down
        )

        with open(path, "w") as f:
            f.write(migration_file)
            f.flush()
            os.fsync(f.fileno())

        sleep(0.5)  # Added to ensure correct working of os getting files

    def _load_migration_files(self) -> List[str]:
        if not os.path.exists(self.migration_folder):
            return []
        return sorted(
            [f[:-3] for f in os.listdir(self.migration_folder) if f.endswith(".py")]
        )

    def _get_next_migration_number(self) -> int:
        """
        Determines the next sequential migration number based on existing files.
        Returns:
            int: The next migration number.
        """
        migrations_in_files = self._load_migration_files()
        return max(len(migrations_in_files) + 1, 1)

    def if_migration_file_with_same_name_exists(self, migration_name: str) -> bool:
        existing_files = [
            self.strip_migration_filename_to_name_only(filename)
            for filename in self._load_migration_files()
        ]
        return migration_name in existing_files

    def strip_migration_filename_to_name_only(self, filename: str) -> str:
        return filename[4:]
