#TODO This is SQLGENERATOR FOR POSTGRES DATABASE ONLY


class SQLGenerator:
    @staticmethod
    def create_table_sql(model):
        """Generate a CREATE TABLE SQL statement based on the model."""
        fields = []
        for field_name, field_info in model.db_fields().items():
            field_def = f"{field_name} {SQLGenerator.field_type(field_info)}"
            if field_info.primary_key:
                field_def += " PRIMARY KEY"
            if field_info.unique:
                field_def += " UNIQUE"
            fields.append(field_def)
        return f"CREATE TABLE IF NOT EXISTS {model.__tablename__} ({', '.join(fields)});"

    @staticmethod
    def alter_table_sql(model, current_schema):
        """Generate ALTER TABLE statements to align the database with the model."""
        # Compare current schema with model
        changes = []
        for field_name, field_info in model.db_fields().items():
            if field_name not in current_schema:
                changes.append(
                    f"ALTER TABLE {model.__tablename__} ADD COLUMN {field_name} {SQLGenerator.field_type(field_info)};"
                )
        return changes

    @staticmethod
    def add_column_sql(model, field_name):
        """Generate an ADD COLUMN SQL statement for a new field."""
        field_info = model.db_fields()[field_name]
        return f"ALTER TABLE {model.__tablename__} ADD COLUMN {field_name} {SQLGenerator.field_type(field_info)};"

    @staticmethod
    def modify_column_sql(model, field_name):
        """Generate a MODIFY COLUMN SQL statement for an existing field."""
        field_info = model.db_fields()[field_name]
        return f"ALTER TABLE {model.__tablename__} ALTER COLUMN {field_name} TYPE {SQLGenerator.field_type(field_info)};"



    @staticmethod
    def field_type(field_info):
        """Map field info to SQL type."""
        # Simplified mapping. Expand as necessary.
        return "VARCHAR(255)" if field_info.default is None else "TEXT"