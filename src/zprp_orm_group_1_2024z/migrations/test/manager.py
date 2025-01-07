import importlib
import os
from typing import List
from typing import get_origin, get_args, Union
import logging
import re

from zprp_orm_group_1_2024z.models.Field import FieldInfo
from zprp_orm_group_1_2024z.crud.select import Select, select
from zprp_orm_group_1_2024z.managers.i_base_manager import BaseManagerInterface
from zprp_orm_group_1_2024z.migrations.migration_model import MigrationLogModel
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
                module = importlib.import_module(f"{self.migration_folder}.{migration_file}")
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
    def generate_migration(self, migration_name: str, models=None):
        """
        Generate a new migration file with SQL placeholders or content.
        Args:
            name (str): The name of the migration.
            models (Optional[list]): A list of models for generating SQL.
        """
        # if self.if_migration_file_with_same_name_exists(migration_name):
        #     print(f"Migration {migration_name} already exists")
        #     return

        sequential_number = str(self._get_next_migration_number()).zfill(3)
        filename = f"{sequential_number}_{migration_name}.py"
        path = os.path.join(self.migration_folder, filename)

        os.makedirs(self.migration_folder, exist_ok=True)  # Ensure folder exists

        up_statements = []
        down_statements = []

        for model in models:
            table_name = model.__tablename__
            current_schema = self._get_current_table_schema(table_name)
            logging.info(f"Current schema for {table_name}: {current_schema}")



            if not current_schema:
                logging.info(f"No Schema in DB - Creating table {table_name}")
                # Generate 'up' SQL (e.g., CREATE TABLE)
                up_statements.append(SQLGenerator.create_table_sql(model))
                # Generate 'down' SQL (e.g., DROP TABLE)
                down_statements.append(f"DROP TABLE IF EXISTS {model.__tablename__};")
            else:
                logging.info(f"ALTER: Schema in DB - Altering table {table_name}")
                alter_statements = self._generate_alter_table_sql(model, current_schema)
                if alter_statements:
                    logging.info(f"ALTER: sql_statements: {alter_statements}")
                    up_statements.extend(alter_statements)
                    down_statements.extend(self._generate_revert_alter_table_sql(model, current_schema))


        with open(path, "w") as f:
            f.write(getMigrationFile(up_statements, down_statements))
            f.flush()
            os.fsync(f.fileno())

        print(f"Generated migration: {filename}")


    def _get_current_table_schema(self, table_name: str) -> dict:
        """
        Retrieve the current schema of the table from the database.
        Args:
            table_name (str): The name of the table.
        Returns:
            dict: The current schema of the table.
        """
        query = f"""
        SELECT column_name, data_type, is_nullable, character_maximum_length
        FROM information_schema.columns
        WHERE table_name = '{table_name.lower()}';
        """
        result = self.engine.exec(query)
        return {row['column_name']: row for row in result} if result else None

    def _generate_alter_table_sql(self, model, current_schema: dict) -> List[str]:
        """
        Generate ALTER TABLE statements based on schema differences.
        Args:
            model: The model to compare.
            current_schema (dict): The current schema of the table.
        Returns:
            List[str]: List of ALTER TABLE SQL statements.
        """
        alter_statements = []
        # Compare model fields with current schema
        model_fields = model.__fields__  # Assuming your models have __fields__ attribute

        for field_name, field_properties in model.db_fields().items():
            if field_name not in current_schema:
                # Column doesn't exist, add it
                logging.info(f"ALTER - column not in schema - Adding column {field_name} to {model.__tablename__}")
                alter_statements.append(SQLGenerator.add_column_sql(model, field_name)) #TODO
            else:
                # Check for differences and modify if necessary
                logging.info(f"ALTER - Column in schema - Modifying column {field_name} in {model.__tablename__}")
                current_field = current_schema[field_name]
                if self._has_field_changed(field_properties, current_field):
                    logging.info(f"ALTER - Column in schema + CHANGED - Modifying column {field_name} in {model.__tablename__}")
                    alter_statements.append(SQLGenerator.modify_column_sql(model, field_name)) # TODO

        for field_name in current_schema:
            if field_name not in model_fields:
                # Column exists in DB but not in model, drop it
                logging.info(f"ALTER - Column Deleted - Dropping column {field_name} from {model.__tablename__}")
                alter_statements.append(f"ALTER TABLE {model.__tablename__} DROP COLUMN {field_name};")

        return alter_statements


    def _has_field_changed(self, model_field: FieldInfo, current_field: dict) -> bool: #TODO change logic of comparison now it's "shady"
        """
        Compare the FieldInfo with the current field schema from the database.

        Args:
            model_field: An instance of FieldInfo representing the model's field.
            current_field: A dictionary containing the field schema from the database.

        Returns:
            True if there are differences, False otherwise.
        """
        # Map the relevant FieldInfo attributes to the schema attributes
        model_type = self.__get_field_type_name(model_field)

        #TODO fix in future - Nowe we strip NONE so that types match
        model_type = strip_optional(model_type)
        print("MODEL TYPE ",model_type)


        # Convert data types if necessary (e.g., 'character varying' -> 'str')
        db_type_mapping = {
            'character varying': 'str',
            'integer': 'int',
            'boolean': 'bool',
            'text': 'str',
        }
        db_type = db_type_mapping.get(current_field['data_type'])
        print(model_field)
        print(model_type != db_type)
        print(model_type)
        print(db_type)
        return (
            model_type != db_type
        )

    def _generate_revert_alter_table_sql(self, model, current_schema: dict) -> List[str]:
        """
        Generate SQL statements to revert ALTER TABLE changes.
        Args:
            model: The model to compare.
            current_schema (dict): The current schema of the table.
        Returns:
            List[str]: List of SQL statements to revert changes.
        """
        revert_statements = []
        #TODO Implement logic to generate revert SQL for each change made
        # This might include dropping new columns, reverting modified columns, etc.
        return revert_statements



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