from zprp_orm_group_1_2024z.managers.i_base_manager import BaseManagerInterface
from zprp_orm_group_1_2024z.migrations.core.operations.operation import Operation
from zprp_orm_group_1_2024z.session.session import Session


class BaseMigration:

    operations_up: list[Operation] = []
    operations_down: list[Operation] = []

    def up(self, engine: BaseManagerInterface):
        sql_statements: list[str] = []
        for operation in self.operations_up:
            result_generation: str | list[str] = (
                engine.generator.translate_operation_to_SQL(operation)
            )
            if isinstance(result_generation, list):
                for statement in result_generation:
                    sql_statements.append(statement)
            else:
                sql_statements.append(result_generation)
        with Session(engine) as session:
            for statement in sql_statements:
                session.exec(statement)
                session.commit()

    def down(self, engine: BaseManagerInterface):
        sql_statements: list[str] = []
        for operation in self.operations_down:
            result_generation: str | list[str] = (
                engine.generator.translate_operation_to_SQL(operation)
            )
            if isinstance(result_generation, list):
                for statement in result_generation:
                    sql_statements.append(statement)
            else:
                sql_statements.append(result_generation)
        with Session(engine) as session:
            for statement in sql_statements:
                session.exec(statement)
                session.commit()
