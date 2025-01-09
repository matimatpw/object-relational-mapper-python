from abc import ABC
from typing import Type

from zprp_orm_group_1_2024z.migrations.core.operations.column_operations import (
    ColumnOperation,
)
from zprp_orm_group_1_2024z.migrations.core.operations.constraint_operation import (
    Constraint,
)


class UnsupportedConstraintError(TypeError):
    """Error thrown when constraint that doenst exists is used"""


class UnsupportedColumnOperationError(TypeError):
    """Error thrown when constraint that doenst exists is used"""


class Translator(ABC):

    ColumnTranslator: Type["BaseColumnTranslator"]
    ConstraintTranslator: Type["BaseConstraintsTranslator"]

    @classmethod
    def translate_operation_to_SQL(cls, operation: ColumnOperation) -> str:
        """Translate operation object to SQL string in a specific dialect"""
        return cls.ColumnTranslator.translate_column_operation(operation)


class BaseColumnTranslator(ABC):
    translation_map: dict = {}

    @classmethod
    def translate_column_operation(cls, operation: ColumnOperation) -> str:
        """
        Translate a column operation using the translation_map defined
        by the inheriting class.
        """
        # TODO: check if it takes the child's map
        translator_function = cls.translation_map.get(operation.operation_type)

        if not translator_function:
            raise UnsupportedColumnOperationError(
                f"Unsupported operation type: {operation.operation_type}"
            )

        return translator_function(operation)


class BaseConstraintsTranslator(ABC):
    translation_map: dict = {}

    @classmethod
    def translate_constraint_operation(cls, operation: Constraint) -> str:
        """
        Translate a constraint operation using the translation_map defined
        by the inheriting class.
        """

        translator_function = cls.translation_map.get(operation.constraint_type)

        if not translator_function:
            raise UnsupportedConstraintError(
                f"Unsupported constraint type: {operation.constraint_type}"
            )

        return translator_function(operation)
