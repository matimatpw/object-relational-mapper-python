from zprp_orm_group_1_2024z.managers.i_base_manager import BaseManagerInterface
from zprp_orm_group_1_2024z.managers.manager_type import ManagerType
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
            file_data: FieldInfo = files_state.models[model_name][field_name]
            database_data: FieldInfo = database_state.models[model_name][field_name]

            assert file_data.annotation == database_data.annotation
            assert file_data.primary_key == database_data.primary_key
            assert file_data.foreign_key == database_data.foreign_key
            assert file_data.ondelete == database_data.ondelete
            assert file_data.nullable == database_data.nullable
            assert file_data.unique == database_data.unique


def get_database_schema(database_engine: BaseManagerInterface) -> ProjectState:
    state = ProjectState()
    all_models = state.models
    if database_engine.manager_type == ManagerType.POSTGRESQL:
        database_schema = database_engine.exec(POSTGRES_FETCH_SCHEMA_QUERY)

        # print(database_schema, "\n")

        for column in database_schema:
            column_info: FieldInfo = translate_postgres_schema_to_field_info(column, database_engine)
            if column["table_name"] not in all_models:
                all_models[column["table_name"]] = {column["column_name"]: column_info}
            else:
                all_models[column["table_name"]][column["column_name"]] = column_info
    elif database_engine.manager_type == ManagerType.MYSQL:
        pass
    elif database_engine.manager_type == ManagerType.SQLITE:
        pass

    return state


def translate_postgres_schema_to_field_info(column_data, engine: BaseManagerInterface) -> FieldInfo:
    annotation = engine.get_python_type(column_data["data_type"])
    primary_key: bool = True if column_data["is_primary_key"] is not None else False
    foreign_key: str = column_data["foreign_key"]
    ondelete: str = column_data["on_delete"] if column_data["on_delete"] != "NO ACTION" else None
    nullable: bool = True if column_data["is_nullable"] == "YES" else False
    unique: bool = column_data["is_unique"]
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
