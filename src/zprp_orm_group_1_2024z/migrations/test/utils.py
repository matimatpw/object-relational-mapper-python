from typing import List

def getMigrationFile(up_statements: List[str], down_statements: List[str]):
    return f"""
from base_migration import BaseMigration

class Migration(BaseMigration):
    def up(self, engine):
        sql_statements = {repr(up_statements)}
        for statement in sql_statements:
            engine.execute(statement)

    def down(self, engine):
        sql_statements = {repr(down_statements)}
        for statement in sql_statements:
            engine.execute(statement)
"""