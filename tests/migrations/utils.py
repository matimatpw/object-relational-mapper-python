from zprp_orm_group_1_2024z.managers.i_base_manager import BaseManagerInterface
from zprp_orm_group_1_2024z.managers.manager_type import ManagerType
from zprp_orm_group_1_2024z.managers.postgres.postgresql_utils import PostgresqlUtils
from zprp_orm_group_1_2024z.managers.mysql.mysql_utils import MySqlUtils
from zprp_orm_group_1_2024z.migrations.core.manager import MigrationManager
from zprp_orm_group_1_2024z.migrations.core.models.project_state import ProjectState
from zprp_orm_group_1_2024z.models.Field import FieldInfo


def assert_database_state_with_migration_files(manager: MigrationManager, latest_migration_file_number: int = None):
    all_migration_files: list[str] = manager._load_migration_files()
    migrations_files_to_use: list[str] = all_migration_files[:latest_migration_file_number] if latest_migration_file_number else all_migration_files
    if latest_migration_file_number == 0:
        migrations_files_to_use = []

    files_state: ProjectState = manager.migration_introspector.get_project_state_schema(migrations_files_to_use)
    database_state: ProjectState = get_database_schema(manager.engine)
    for model_name, model in files_state.models.items():
        for field_name in model.keys():
            print(f"Model: {model_name}, Field_name: {field_name}, model_name: {model_name}")
            file_data: FieldInfo = files_state.models[model_name][field_name]
            database_data: FieldInfo = database_state.models[model_name][field_name]

            assert file_data.annotation == database_data.annotation
            print(f"File PRI: {file_data.primary_key}, Database PRI: {database_data.primary_key}")
            assert file_data.primary_key == database_data.primary_key
            # fk_ = file_data.foreign_key.split(".") if file_data.foreign_key else None
            # print(fk_)
            print(f"File FK: {file_data.foreign_key}, Database FK: {database_data.foreign_key}")
            if(manager.engine.manager_type != ManagerType.MYSQL):
                assert file_data.foreign_key == database_data.foreign_key
            print(f"File ondelete: {file_data.ondelete}, Database ondelete: {database_data.ondelete}")
            # assert file_data.ondelete == database_data.ondelete
            assert file_data.nullable == database_data.nullable

            print(f"File unique: {file_data.unique}, Database unique: {database_data.unique}")
            assert file_data.unique == database_data.unique


def get_database_schema(database_engine: BaseManagerInterface) -> ProjectState:
    print("Getting database schema")
    print(f"Manager type: {database_engine.manager_type}")
    state = ProjectState()
    all_models = state.models
    if database_engine.manager_type == ManagerType.POSTGRESQL:
        print("Postgres")
        database_schema = database_engine.exec(POSTGRES_FETCH_SCHEMA_QUERY)

        for column in database_schema:
            print("column: ", column)

            column_info: FieldInfo = translate_postgres_schema_to_field_info(column)
            if column["table_name"] not in all_models:
                all_models[column["table_name"]] = {column["column_name"]: column_info}
            else:
                all_models[column["table_name"]][column["column_name"]] = column_info
    if database_engine.manager_type == ManagerType.MYSQL:
        print("MySQL")
        database_schema = database_engine.exec(MYSQL_FETCH_SCHEMA_QUERY)
        for column in database_schema:
            print("column: ", column)
            column_info: FieldInfo = translate_mysql_schema_to_field_info(column)
            if column["table_name"] not in all_models:
                all_models[column["table_name"]] = {column["column_name"]: column_info}
            else:
                all_models[column["table_name"]][column["column_name"]] = column_info
    elif database_engine.manager_type == ManagerType.SQLITE:
        pass

    return state


def translate_postgres_schema_to_field_info(column_data) -> FieldInfo:
    annotation = PostgresqlUtils.get_python_type(column_data["data_type"])
    primary_key: bool = True if column_data["is_primary_key"] is not None else False
    foreign_key: str = column_data["foreign_key"]
    ondelete: str = column_data["on_delete"] if column_data["on_delete"] != "NO ACTION" else None
    nullable: bool = True if column_data["is_nullable"] == "YES" else False
    unique: bool = column_data["is_unique"]
    return FieldInfo(annotation=annotation, primary_key=primary_key, foreign_key=foreign_key,
                     ondelete=ondelete, nullable=nullable, unique=unique)


def translate_mysql_schema_to_field_info(column_data) -> FieldInfo:
    annotation = MySqlUtils.get_python_type(column_data["data_type"])
    primary_key: bool = True if column_data["is_primary_key"] in ["PRI"] else False
    foreign_key: str = column_data["foreign_key"]
    ondelete: str = column_data["on_delete"] if column_data["on_delete"] != "RESTRICT" else None
    nullable: bool = True if column_data["is_nullable"] == "YES" else False
    if column_data['is_primary_key'] in ['UNI']:
            column_data['is_unique'] = 1
    unique: bool = bool(column_data["is_unique"])
    return FieldInfo(annotation=annotation, primary_key=primary_key, foreign_key=foreign_key,
                     ondelete=ondelete, nullable=nullable, unique=unique)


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
    (SELECT ku.REFERENCED_TABLE_NAME
     FROM information_schema.KEY_COLUMN_USAGE ku
     WHERE ku.TABLE_SCHEMA = DATABASE()
     AND ku.TABLE_NAME = c.TABLE_NAME
     AND ku.COLUMN_NAME = c.COLUMN_NAME
     AND ku.REFERENCED_TABLE_NAME IS NOT NULL) AS foreign_key,
    COALESCE((
        SELECT rc.DELETE_RULE
        FROM information_schema.REFERENTIAL_CONSTRAINTS rc
        WHERE rc.CONSTRAINT_SCHEMA = DATABASE()
        AND rc.CONSTRAINT_NAME = ku.CONSTRAINT_NAME
    ), 'RESTRICT') AS on_delete,  -- Default to 'RESTRICT' if no on_delete rule is found
    (SELECT COUNT(*)
     FROM information_schema.STATISTICS s
     WHERE s.TABLE_SCHEMA = DATABASE()
     AND s.TABLE_NAME = c.TABLE_NAME
     AND s.COLUMN_NAME = c.COLUMN_NAME
     AND s.NON_UNIQUE = 1) AS is_unique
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
