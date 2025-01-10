import importlib
import os
from typing import List
from typing import get_origin, get_args, Union
import re

from zprp_orm_group_1_2024z.migrations.core.generators.interfaces import Translator
from zprp_orm_group_1_2024z.migrations.core.schema_introspector.schema_introspector import SchemaIntrospector
from zprp_orm_group_1_2024z.models.BaseModel import BaseModel
from zprp_orm_group_1_2024z.managers.i_base_manager import BaseManagerInterface
from zprp_orm_group_1_2024z.migrations.core.migration_model import MigrationLogModel
from zprp_orm_group_1_2024z.migrations.core.migration_log import MigrationLog
from zprp_orm_group_1_2024z.migrations.core.migration_generation import MigrationGenerator
from zprp_orm_group_1_2024z.migrations.core.base_migration import BaseMigration


class MigrationManager:
    def __init__(self, engine: BaseManagerInterface):
        self.engine = engine
        self.migration_folder = "migrations"
        self.migration_generator = MigrationGenerator()
        self.schema_introspector = SchemaIntrospector(engine)
        MigrationLog.initialize_log_table(engine)

    def apply_migrations(self):
        """
        Apply migration
        """
        applied = set(MigrationLog.get_applied_migrations(self.engine))
        migration_files = self._load_migration_files()

        for migration_file in migration_files:
            if migration_file not in applied:
                module = importlib.import_module(f"{self.migration_folder}.{migration_file}")
                migration : BaseMigration= module.Migration()
                migration.up(self.engine) # in here generator is used to translate operations to SQL
                MigrationLog.record_migration(self.engine, migration_file)
                print(f"Applied migration: {migration_file}")


    def rollback_migration(self, migration_name: str):
        """Rollback migration

        Args:
            migration_name (str): migration name
        """
        applied = MigrationLog.get_applied_migrations(self.engine)
        if not applied:
            print("No migrations to roll back.")
            return

        migration_to_rollback_to_index: str = applied.index(migration_name)

        for i in range(len(applied) - 1, migration_to_rollback_to_index - 1, -1):
            last_migration = applied[i]
            module = importlib.import_module(f"{self.migration_folder}.{last_migration}")
            migration = module.Migration()
            migration.down(self.engine)  # Call the `down` method of the migration
            print(last_migration)
            migration_model: MigrationLogModel = MigrationLogModel(migration_name=last_migration)
            self.engine.delete_one(migration_model, obj_field="migration_name", obj_value=last_migration)
            print(f"Rolled back migration: {last_migration}")

        print("Rollback completed.")

    # TODO migration - powinno pozwalac robic rozne zmiany do tabeli np.
    # dodanie kolumny, usuniecie kolumny, modyfikacja kolumny (np. zamiana ze stringa na number, nullable na not nullable itp),
    # dodanie constraintu, usuniecie constraintu i narazie chyba wystarczy
    def generate_migration(self, migration_name: str, models: list[BaseModel] = None):
        """
        Generate a new migration file with SQL placeholders or content.
        Args:
            name (str): The name of the migration.
            models (Optional[list]): A list of models for generating SQL.
        """
        if self.if_migration_file_with_same_name_exists(migration_name):
            print(f"Migration {migration_name} already exists")
            return

        sequential_number = str(self._get_next_migration_number()).zfill(3)
        filename = f"{sequential_number}_{migration_name}.py"
        path = os.path.join(self.migration_folder, filename)

        os.makedirs(self.migration_folder, exist_ok=True)

        operations_up, operations_down = self.schema_introspector.compare_models_schemas(models)
        migration_file: str = self.migration_generator.generate_migration_file(operations_up, operations_down)

        with open(path, "w") as f:
            f.write(migration_file)
            f.flush()
            os.fsync(f.fileno())


    def _load_migration_files(self) -> List[str]:
        if not os.path.exists(self.migration_folder):
            return []
        return sorted(
            [f[:-3] for f in os.listdir(self.migration_folder) if f.endswith('.py')]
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
        existing_files = [self.strip_migration_filename_to_name_only(filename) for filename in self._load_migration_files()]
        return migration_name in existing_files

    def strip_migration_filename_to_name_only(self, filename: str) -> str:
        return filename[4:]


    def __get_field_type_name(self,model_field):
        annotation = model_field.annotation
        print("ANNOTATION  ",annotation)
        origin = get_origin(annotation)

        if origin is Union:
            # Handling typing.Union
            annotation = get_args(annotation)[0]
        elif isinstance(annotation, type):
            # Handle standard types like str, int, etc.
            return annotation.__name__.lower()
        elif hasattr(annotation, '__name__'):
            # Handle special cases with a __name__ attribute
            return annotation.__name__.lower()
        else:
            # If it doesn't have a __name__, return a generic description
            return str(annotation).lower()

def strip_optional(model_type: str) -> str:
    """Strips ' | None' from a type to return the base type."""
    # Regular expression to remove the optional part (i.e., ' | None')
    stripped_type = re.sub(r" \| none", "", model_type)
    return stripped_type

#TODO - pytania:
# czy po dodaniu nowego pola do modelu
# w plikach migracyjnych powinnismy miec w sql_statements tylko dodatkowo ADD NOWE_POLE czy
# rowniez pozostale sql_statementy ALTER TABLE ALTER COLUMN id TYPE...    ???