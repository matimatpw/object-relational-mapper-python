from zprp_orm_group_1_2024z.adapters.base_adapter import BaseColumn
from zprp_orm_group_1_2024z.adapters.typing.sqlite3_typing import SQLite3Typing
from zprp_orm_group_1_2024z.inspectors.base_inspector import BaseInspector
import sqlite3
from typing import Any


class SQLite3Inspector(BaseInspector):

    def get_tables_names(self) -> list[str]:

        # WARNING: temp
        return [""]

    def get_tables(self) -> list[SQLite3Typing.Table]:
        tables = []
        tables_names = []
        # foreign_keys = []

        for table_name in tables_names:
            table_columns = self.get_table_columns(table_name)

            tables.append(
                SQLite3Typing.Table(
                    name=table_name, columns=table_columns, table_constraints=set()
                )
            )
        return tables

    def get_table_columns(self, table_name: str) -> list[BaseColumn[Any]]:
        pass

    def _execute_query(self, query: str) -> list[Any]:
        """
        Execute query in SQLite3 database
        returns its result
        """

        # WARNING: temp
        db_path = ""
        with sqlite3.connect(db_path) as conn:
            cursor = conn.cursor()
            cursor.execute(query)
            conn.commit()
            data = cursor.fetchall()
            cursor.close()
        return data
