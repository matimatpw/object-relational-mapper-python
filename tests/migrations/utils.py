from zprp_orm_group_1_2024z.managers.i_base_manager import BaseManagerInterface
from zprp_orm_group_1_2024z.managers.manager_type import ManagerType
from zprp_orm_group_1_2024z.managers.postgres.postgresql_utils import PostgresqlUtils
from zprp_orm_group_1_2024z.managers.mysql.mysql_utils import MySqlUtils
from zprp_orm_group_1_2024z.managers.sqlite.sqlite_utils import SqliteUtils
from zprp_orm_group_1_2024z.migrations.core.manager import MigrationManager
from zprp_orm_group_1_2024z.migrations.core.models.project_state import ProjectState
from zprp_orm_group_1_2024z.models.Field import FieldInfo


def assert_database_state_with_migration_files(
    manager: MigrationManager, latest_migration_file_number: int = None
):
    all_migration_files: list[str] = manager._load_migration_files()
    migrations_files_to_use: list[str] = (
        all_migration_files[:latest_migration_file_number]
        if latest_migration_file_number
        else all_migration_files
    )
    if latest_migration_file_number == 0:
        migrations_files_to_use = []

    files_state: ProjectState = manager.migration_introspector.get_project_state_schema(
        migrations_files_to_use
    )
    database_state: ProjectState = get_database_schema(manager.engine)

    # print("database_state: ", database_state.models)
    for model_name, model in files_state.models.items():
        for field_name in model.keys():
            file_data: FieldInfo = files_state.models[model_name][field_name]
            database_data: FieldInfo = database_state.models[model_name][field_name]

            print(f"Model: {model_name}, Field: {field_name}")
            print(f"From Migration Files - Unique: {file_data.unique}")
            print(f"From Database Schema - Unique: {database_data.unique}")

            assert file_data.annotation == database_data.annotation
            assert file_data.primary_key == database_data.primary_key
            assert file_data.foreign_key == database_data.foreign_key
            assert file_data.nullable == database_data.nullable
            assert file_data.unique == database_data.unique


def get_database_schema(database_engine: BaseManagerInterface) -> ProjectState:
    state = ProjectState()
    all_models = state.models
    if database_engine.manager_type == ManagerType.POSTGRESQL:
        database_schema = database_engine.exec(POSTGRES_FETCH_SCHEMA_QUERY)
        for column in database_schema:
            column_info: FieldInfo = translate_postgres_schema_to_field_info(column)
            if column["table_name"] not in all_models:
                all_models[column["table_name"]] = {column["column_name"]: column_info}
            else:
                all_models[column["table_name"]][column["column_name"]] = column_info

    if database_engine.manager_type == ManagerType.MYSQL:
        database_schema = database_engine.exec(MYSQL_FETCH_SCHEMA_QUERY)

        for column in database_schema:
            column_info: FieldInfo = translate_mysql_schema_to_field_info(column)
            if column["table_name"] not in all_models:
                all_models[column["table_name"]] = {column["column_name"]: column_info}
            else:
                all_models[column["table_name"]][column["column_name"]] = column_info

    elif database_engine.manager_type == ManagerType.SQLITE:
        # Fetch the SQLite schema using the helper function
        sqlite_schema = get_sqlite_schema(database_engine)
        for column in sqlite_schema:
            column_info: FieldInfo = translate_mysql_schema_to_field_info(column)
            if column["table_name"] not in all_models:
                all_models[column["table_name"]] = {column["column_name"]: column_info}
            else:
                all_models[column["table_name"]][column["column_name"]] = column_info

    return state


def get_sqlite_schema(database_engine: BaseManagerInterface) -> list:
    """
    Fetch the schema for SQLite and return a flat list where each dictionary represents a column's metadata.
    The list contains all tables and their columns.
    """
    schema = []

    # Get the list of tables from sqlite_master, excluding sqlite_sequence
    tables = database_engine.exec(
        "SELECT name FROM sqlite_master WHERE type='table' AND name != 'sqlite_sequence'"
    )

    for table in tables:
        table_name = table["name"]

        # Get the columns for the table using pragma_table_info
        columns = database_engine.exec(f"PRAGMA table_info({table_name});")

        # Get unique constraints from sqlite_master (indexes with UNIQUE)
        indexes = database_engine.exec(
            f"SELECT name, sql FROM sqlite_master WHERE type='index' AND tbl_name='{table_name}'"
        )

        # Create a set of columns that are part of a unique index
        unique_columns = set()
        for index in indexes:
            if index.get("sql") and "UNIQUE" in index["sql"]:
                # Parse the index definition to find columns involved in the UNIQUE constraint
                start_idx = index["sql"].find("(") + 1
                end_idx = index["sql"].find(")")
                unique_columns.update(
                    [col.strip() for col in index["sql"][start_idx:end_idx].split(",")]
                )

        # Process each column in the table
        for column in columns:
            column_name = column["name"]
            column_info = {
                "table_name": table_name,
                "column_name": column_name,
                "is_nullable": (
                    "YES" if column["notnull"] == 1 else "NO"
                ),  # Check for NULL/NOT NULL
                "data_type": column["type"],  # The column data type (e.g., varchar)
                "is_primary_key": (
                    "PRI" if column["pk"] == 1 else "UNI" if column["pk"] == 0 else ""
                ),
                "foreign_key": None,  # This can be set later if required
                "on_delete": None,  # This should be fetched if available
                "is_unique": column_unique(database_engine, table_name, column_name),
            }

            schema.append(column_info)

    return schema


def column_unique(database_connection, table_name, column_name):
    """
    Check if a column in a given table has a unique constraint in SQLite.

    Args:
        database_connection: SQLite database connection object.
        table_name (str): The name of the table.
        column_name (str): The name of the column to check.

    Returns:
        bool: True if the column has a unique constraint, False otherwise.
    """
    index_list = database_connection.exec(f"PRAGMA index_list({table_name});")
    for index in index_list:
        if index["unique"] == 1:  # Check if the index is unique
            index_name = index["name"]
            index_info = database_connection.exec(f"PRAGMA index_info({index_name});")
            # Check if the column is part of this unique index
            if any(column["name"] == column_name for column in index_info):
                return True
    return False


def translate_postgres_schema_to_field_info(column_data) -> FieldInfo:
    annotation = PostgresqlUtils.get_python_type(column_data["data_type"])
    primary_key: bool = True if column_data["is_primary_key"] is not None else False
    foreign_key: str = column_data["foreign_key"]
    ondelete: str = (
        column_data["on_delete"] if column_data["on_delete"] != "NO ACTION" else None
    )
    nullable: bool = True if column_data["is_nullable"] == "YES" else False
    unique: bool = column_data["is_unique"]
    return FieldInfo(
        annotation=annotation,
        primary_key=primary_key,
        foreign_key=foreign_key,
        ondelete=ondelete,
        nullable=nullable,
        unique=unique,
    )


def translate_mysql_schema_to_field_info(column_data) -> FieldInfo:
    annotation = MySqlUtils.get_python_type(column_data["data_type"])
    primary_key: bool = True if column_data["is_primary_key"] in ["PRI"] else False
    foreign_key: str = column_data["foreign_key"]
    ondelete: str = (
        column_data["on_delete"] if column_data["on_delete"] != "RESTRICT" else None
    )
    nullable: bool = True if column_data["is_nullable"] == "YES" else False
    if column_data["is_primary_key"] in ["UNI"]:
        column_data["is_unique"] = 1

    unique: bool = bool(column_data.get("is_unique", False))

    return FieldInfo(
        annotation=annotation,
        primary_key=primary_key,
        foreign_key=foreign_key,
        ondelete=ondelete,
        nullable=nullable,
        unique=unique,
    )


def translate_sqlite_schema_to_field_info(column_data) -> FieldInfo:
    print("=========cl=========:", column_data)
    annotation = SqliteUtils.get_python_type(column_data["data_type"])
    primary_key: bool = True if column_data["is_primary_key"] in ["PRI"] else False
    foreign_key: str = column_data["foreign_key"]
    ondelete: str = (
        column_data["on_delete"] if column_data["on_delete"] != "RESTRICT" else None
    )
    nullable: bool = True if column_data["is_nullable"] == "YES" else False

    # Adjust this part for handling UNIQUE constraints in SQLite
    unique: bool = bool(column_data["is_unique"])

    return FieldInfo(
        annotation=annotation,
        primary_key=primary_key,
        foreign_key=foreign_key,
        ondelete=ondelete,
        nullable=nullable,
        unique=unique,
    )


POSTGRES_FETCH_SCHEMA_QUERY: str = """
SELECT
    t.table_name,
    c.column_name,
    c.is_nullable,
    CASE
        WHEN tc.constraint_type = 'PRIMARY KEY'
             AND (ccu.table_name IS NOT NULL OR ccu.column_name IS NOT NULL)
        THEN CONCAT(ccu.table_name, '.', ccu.column_name)
        ELSE NULL
    END AS is_primary_key,
    EXISTS (
        SELECT 1
        FROM information_schema.table_constraints tc
        JOIN information_schema.key_column_usage kcu ON tc.constraint_name = kcu.constraint_name
        WHERE tc.constraint_type = 'UNIQUE'
        AND tc.table_name = t.table_name
        AND kcu.column_name = c.column_name
    ) AS is_unique,
    c.data_type,
    fk.delete_rule AS on_delete,
    CASE
        WHEN tc.constraint_type = 'FOREIGN KEY'
             AND (ccu.table_name IS NOT NULL OR ccu.column_name IS NOT NULL)
        THEN CONCAT(ccu.table_name, '.', ccu.column_name)
        ELSE NULL
    END AS foreign_key
FROM
    information_schema.tables t
JOIN
    information_schema.columns c ON t.table_schema = c.table_schema AND t.table_name = c.table_name
LEFT JOIN
    information_schema.table_constraints tc ON t.table_schema = tc.table_schema
    AND t.table_name = tc.table_name
    AND tc.constraint_name IN (
        SELECT constraint_name
        FROM information_schema.key_column_usage
        WHERE column_name = c.column_name AND table_name = t.table_name
    )
LEFT JOIN
    information_schema.referential_constraints fk ON fk.constraint_name = tc.constraint_name
LEFT JOIN
    information_schema.constraint_column_usage ccu ON ccu.constraint_name = tc.constraint_name
WHERE
    t.table_type = 'BASE TABLE'
    AND t.table_schema = 'public';
"""

MYSQL_FETCH_SCHEMA_QUERY: str = """
SELECT
    c.TABLE_NAME AS table_name,
    c.COLUMN_NAME AS column_name,
    c.IS_NULLABLE AS is_nullable,
    c.DATA_TYPE AS data_type,
    c.COLUMN_KEY AS is_primary_key,
    (SELECT CONCAT(ku.REFERENCED_TABLE_NAME, '.', ku.REFERENCED_COLUMN_NAME)
     FROM information_schema.KEY_COLUMN_USAGE ku
     WHERE ku.TABLE_SCHEMA = DATABASE()
     AND ku.TABLE_NAME = c.TABLE_NAME
     AND ku.COLUMN_NAME = c.COLUMN_NAME
     AND ku.REFERENCED_TABLE_NAME IS NOT NULL
     AND ku.REFERENCED_COLUMN_NAME IS NOT NULL) AS foreign_key,
    COALESCE((
        SELECT rc.DELETE_RULE
        FROM information_schema.REFERENTIAL_CONSTRAINTS rc
        WHERE rc.CONSTRAINT_SCHEMA = DATABASE()
        AND rc.CONSTRAINT_NAME = ku.CONSTRAINT_NAME
    ), 'RESTRICT') AS on_delete,
    (SELECT COUNT(*)
     FROM information_schema.TABLE_CONSTRAINTS tc
     JOIN information_schema.KEY_COLUMN_USAGE ku
     ON tc.CONSTRAINT_NAME = ku.CONSTRAINT_NAME
     AND tc.TABLE_SCHEMA = ku.TABLE_SCHEMA
     AND tc.TABLE_NAME = ku.TABLE_NAME
     WHERE tc.TABLE_SCHEMA = DATABASE()
     AND tc.TABLE_NAME = c.TABLE_NAME
     AND ku.COLUMN_NAME = c.COLUMN_NAME
     AND tc.CONSTRAINT_TYPE = 'UNIQUE') as is_unique
FROM
    information_schema.COLUMNS c
LEFT JOIN
    information_schema.KEY_COLUMN_USAGE ku
    ON ku.TABLE_SCHEMA = DATABASE()
    AND ku.TABLE_NAME = c.TABLE_NAME
    AND ku.COLUMN_NAME = c.COLUMN_NAME
WHERE
    c.TABLE_SCHEMA = DATABASE();
"""
