from zprp_orm_group_1_2024z.managers.i_base_manager import BaseManagerInterface
from zprp_orm_group_1_2024z.migrations.core.operations.operation import Operation
from zprp_orm_group_1_2024z.session.session import Session

class BaseMigration:

    operations_up: list[Operation] = []
    operations_down: list[Operation] = []

    def up(self, engine: BaseManagerInterface):
        sql_statements: list[str] = []
        for operation in self.operations_up:
            sql_statements.append(engine.generator.translate_operation_to_SQL(operation))
            print("SQL_STATEMENTS -> " ,sql_statements)
        with Session(engine) as session:
            for statement in sql_statements:
                session.exec(statement)


    def down(self, engine: BaseManagerInterface):
        sql_statements: list[str] = []
        for operation in self.operations_down:
            sql_statements.append(engine.generator.translate_operation_to_SQL(operation))
        with Session(engine) as session:
            for statement in sql_statements:
                session.exec(statement)