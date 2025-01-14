import argparse
from datetime import datetime
import sys
import os
import importlib.util
import pathlib
from dotenv import load_dotenv
from zprp_orm_group_1_2024z.managers.engine import create_engine
from zprp_orm_group_1_2024z.migrations.core.manager import MigrationManager
from zprp_orm_group_1_2024z.models.BaseModel import BaseModel
import logging


load_dotenv()

POSTGRESQL_DB_SETTINGS = {
    "host": os.getenv("POSTGRESQL_HOST", "127.0.0.1"),
    "port": os.getenv("POSTGRESQL_PORT", "5432"),
    "database": os.getenv("POSTGRESQL_DATABASE", "postgres"),
    "user": os.getenv("POSTGRESQL_USER", "postgres"),
    "password": os.getenv("POSTGRESQL_PASSWORD", "postgres"),
}

SQLITE_DB_SETTINGS = {
    "path": os.getenv("SQLITE_PATH", ":memory:"),
}

MY_SQL_DB_SETTINGS = {
    "host": os.getenv("MYSQL_HOST", "localhost"),
    "user": os.getenv("MYSQL_USER", "user"),
    "password": os.getenv("MYSQL_PASSWORD", "password"),
    "db": os.getenv("MYSQL_DATABASE", "database"),
    "port": int(os.getenv("MYSQL_PORT", 3306)),
}


def load_base_model_classes():
    """
    Dynamically import all Python files in a folder to ensure BaseModel subclasses are loaded.
    """
    models_directory = os.getenv("MODELS_DIRECTORYY", "example_models")

    base_dir = pathlib.Path(models_directory)

    for file in base_dir.rglob("*.py"):
        if file.name == "__init__.py":
            continue

        module_name = file.stem
        spec = importlib.util.spec_from_file_location(module_name, file)
        module = importlib.util.module_from_spec(spec)
        sys.modules[module_name] = module
        spec.loader.exec_module(module)


def main():
    load_base_model_classes()

    parser = argparse.ArgumentParser(description="ORM Command-line Utility")

    parser.add_argument(
        "command",
        type=str,
        help="The parameter to pass (e.g., 'generate', 'apply', 'rollback')",
        choices=["generate", "apply", "rollback"],
    )

    parser.add_argument(
        "--database",
        type=str,
        help="The parameter to pass (e.g., 'postgres', 'mysql', 'sqlite')",
        choices=["postgres", "mysql", "sqlite"],
        default="postgres",
    )

    parser.add_argument("--migration_number", type=int, default=None)

    args = parser.parse_args()

    database_type: str = "POSTGRESQL"
    database_settings = POSTGRESQL_DB_SETTINGS

    if args.database == "postgres":
        database_type = "POSTGRESQL"
        database_settings = POSTGRESQL_DB_SETTINGS
    elif args.database == "mysql":
        database_type = "MYSQL"
        database_settings = MY_SQL_DB_SETTINGS
    elif args.database == "sqlite":
        database_type = "SQLITE"
        database_settings = SQLITE_DB_SETTINGS

    engine = create_engine(database_type, database_settings)
    manager = MigrationManager(engine, "migrations")

    if args.command == "generate":
        migrate(manager)
    elif args.command == "apply":
        apply(manager)
    elif args.command == "rollback":
        rollback(manager, args.migration_number)
    else:
        logging.error(f"Unknown command: {args.command}")
        sys.exit(1)


def migrate(manager: MigrationManager):
    logging.info("Running database migrations...")
    for subclass in BaseModel.subclasses:
        print(subclass)
        print("\n")
    manager.generate_migration(
        datetime.now().replace(microsecond=0).isoformat(), BaseModel.subclasses
    )
    logging.info("Migrations have been generated.")


def apply(manager: MigrationManager):
    logging.info("Applying migrations to database...")
    manager.apply_migrations()
    logging.info("Migrations have been applied to database.")


def rollback(manager: MigrationManager, migration_number: int):
    logging.info("Rolling back the last migration...")
    manager.rollback_migration(migration_number)
    logging.info("Last migration has been rolled back.")


if __name__ == "__main__":
    main()
