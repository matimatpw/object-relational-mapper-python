from typing import Dict
from zprp_orm_group_1_2024z.migrations.test.sql_generator import SQLGenerator


class SchemaIntrospector:
    @staticmethod
    def get_current_schema(engine, tablename: str) -> Dict[str, str]:
        """Fetch the current table schema from the database."""
        result = engine.query(f"PRAGMA table_info({tablename})")  # SQLite example
        return {row['name']: row['type'] for row in result}

    @staticmethod
    def compare_to_models(engine, models):
        """Generate SQL to sync the database schema with the models."""
        changes = []
        for model in models:
            current_schema = SchemaIntrospector.get_current_schema(engine, model.__tablename__)
            if not current_schema:
                changes.append(SQLGenerator.create_table_sql(model))
            else:
                changes += SQLGenerator.alter_table_sql(model, current_schema)
        return changes