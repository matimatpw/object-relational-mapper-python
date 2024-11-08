from zprp_orm_group_1_2024z.adapters.base_adapter import BaseAdapter
from zprp_orm_group_1_2024z.inspectors.sqlite3.sqlite3_inspector import SQLite3Inspector


class SQLite3Adapter(BaseAdapter):

    tables: list[Table]

    def __init__(self) -> None:
        self.tables = []

    def create_table(self, table):
        self.tables.append(table)

    def execute_migration(self, preview: bool = False):

        self.inspector = SQLite3Inspector()

        db_tables = self.inspector.get_tables()

        state_manager = StateManager[Table](
            db_tables=db_tables, schema_tables=self.tables
        )

        MigrationElement.operations = state_manager.get_operations()

        if not preview:
            SQLite3Executor.execute_operations(MigrationElement.operations)
