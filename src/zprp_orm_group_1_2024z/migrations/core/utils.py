from typing import List



# TODO tworzenie migracji - zmodyfikowac aby migracje wykorzystywaly dependencies i zamiast rollbackowac
# wszystko co bylo po tej migracji rollbackowac dependency rekurencyjnie aż zadne dependency danej migracji nie pozostanie
# i wtedy rollbackowac podaną migracje, to samo tyczy się kiedy apply jest robiony
def getMigrationFile(up_statements: List[str], down_statements: List[str]):
    return f"""
from zprp_orm_group_1_2024z.migrations.migration import BaseMigration
from zprp_orm_group_1_2024z.managers.i_base_manager import BaseManagerInterface
from zprp_orm_group_1_2024z.session.session import Session

class Migration(BaseMigration):
    def up(self, engine: BaseManagerInterface):
        with Session(engine) as session:
            sql_statements = {repr(up_statements)}
            for statement in sql_statements:
                session.exec(statement)

    def down(self, engine: BaseManagerInterface):
        with Session(engine) as session:
            sql_statements = {repr(down_statements)}
            for statement in sql_statements:
                session.exec(statement)
"""