from zprp_orm_group_1_2024z.managers.i_base_manager import BaseManagerInterface
from zprp_orm_group_1_2024z.migrations.core.operations.operation import Operation
from zprp_orm_group_1_2024z.session.session import Session


class BaseMigration:

    operations_up: list[Operation] = []
    operations_down: list[Operation] = []

    def up(self, engine: BaseManagerInterface):
        self._run_operations(self.operations_up, engine)

    def down(self, engine: BaseManagerInterface):
        self._run_operations(self.operations_down, engine)

    def _run_operations(
        self, operations: list[Operation], engine: BaseManagerInterface
    ):
        sql_statements: list[str] = []
        for operation in operations:
            result_generation: str | list[str] = (
                engine.generator.translate_operation_to_SQL(operation)
            )
            if isinstance(result_generation, list):
                for statement in result_generation:
                    print("STATEMENT -> ", statement)
                    sql_statements.append(statement)
            else:
                sql_statements.append(result_generation)
        with Session(engine) as session:
            for statement in sql_statements:
                print('Statement: ', statement)
                session.exec(statement)
                session.commit()
