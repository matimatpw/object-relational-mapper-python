from abc import ABC, abstractmethod
from os import stat
from typing import Callable, Dict, Type

from zprp_orm_group_1_2024z.migrations.core.operations.column_operations import (
    AddColumnOperation,
    ColumnOperation,
    DeleteColumnOperation,
    OperationType,
)
from zprp_orm_group_1_2024z.migrations.core.operations.constraint_operation import (
    Constraint,
    ConstraintType,
)
from zprp_orm_group_1_2024z.migrations.core.operations.operation import Operation

from zprp_orm_group_1_2024z.migrations.core.operations.table_operations import (
    CreateTableOperation,
    DropTableOperation,
    TableOperation,
)

class UnsupportedConstraintError(TypeError):
    """Error thrown when constraint that doenst exists is used"""


class UnsupportedColumnOperationError(TypeError):
    """Error thrown when constraint that doenst exists is used"""


class Translator(ABC):

    ColumnTranslator: Type["BaseColumnTranslator"]
    ConstraintTranslator: Type["BaseConstraintsTranslator"]
    TableTranslator: Type["BaseTableTranslator"]

    def translate_operation_to_SQL(self, operation: Operation) -> str:
        """Translate operation object to SQL string in a specific dialect"""
        if isinstance(operation, ColumnOperation):
            return self.ColumnTranslator.translate(operation)
        elif isinstance(operation, Constraint):
            return self.ConstraintTranslator.translate(operation)
        elif isinstance(operation, TableOperation):
            return self.TableTranslator.translate(operation)
        else:
            raise TypeError(f"Unsupported operation type: {type(operation).__name__}")


class BaseColumnTranslator(ABC):
    """
    An abstract base class for translating column operations into SQL statements.

    Subclasses of this class should provide specific implementations for translating
    different types of column operations (e.g. ALTER, ADD COLUMN, DROP COLUMN) into
    raw SQL strings for a specific database dialect.


    IMPORTANT: method "translate" is based on translation_map, each concrete implementation
    should attach their methods to translation_map
    """

    translation_map: Dict[OperationType, Callable[[ColumnOperation], str]] = {}

    @classmethod
    def translate(cls, operation: ColumnOperation) -> str:
        """
        Translate a column operation using the translation_map defined
        by the inheriting class.
        """
        # TODO: check if it takes the child's map
        translator_function = cls.translation_map.get(operation.operation_type)
        print("translation func: ", str(translator_function.__qualname__))

        if not translator_function:
            raise UnsupportedColumnOperationError(
                f"Unsupported operation type: {operation.operation_type}"
            )
        print("calling func: " , translator_function.__name__)
        return translator_function(operation)

    @staticmethod
    @abstractmethod
    def translate_add_column_operation(operation: AddColumnOperation) -> str:
        """
        Translates an `AddColumnOperation` into a raw SQL statement in the dialect of a specific database (e.g., SQLite, PostgreSQL, MySQL).

        This method should be implemented by specific database dialects, as each database has its own syntax for
        adding a new column to an existing table.
        Args:
            operation (AddColumnOperation): An instance of `AddColumnOperation` which contains the data for adding a column to a table.

        Returns:
            str: A raw SQL string that represents the `ALTER TABLE` statement to add the new column.
            The returned SQL should follow the specific syntax of the target database dialect, such as SQLite or PostgreSQL.

        Example:
            For SQLite, the output could be:
            "ALTER TABLE employees ADD COLUMN department_id INTEGER REFERENCES departments (id) CHECK (department_id > 0);"

        """

    @staticmethod
    @abstractmethod
    def translate_delete_column_operation(operation: DeleteColumnOperation) -> str:
        """
        Translates a `DeleteColumnOperation` into a raw SQL statement in the dialect of a specific database (e.g., SQLite, PostgreSQL, MySQL).

        This method should be implemented by specific database dialects, as each database has its own syntax for
        deleting a column from an existing table.

        Args:
            operation (DeleteColumnOperation): An instance of `DeleteColumnOperation` which contains the data for deleting a column from a table.

        Returns:
            str: A raw SQL string that represents the `ALTER TABLE` statement to delete the column.
            The returned SQL should follow the specific syntax of the target database dialect, such as SQLite or PostgreSQL.

        Example:
            For SQLite, the output could be:
            "ALTER TABLE employees DROP COLUMN department_id;"
        """

    @staticmethod
    @abstractmethod
    def translate_alter_column_operation(operation: ColumnOperation) -> str:
        """
        Translates an `AlterColumnOperation` into a raw SQL statement in the dialect of a specific database (e.g., SQLite, PostgreSQL, MySQL).

        This method should be implemented by specific database dialects, as each database has its own syntax for
        altering a column in an existing table.

        Args:
            operation (AlterColumnOperation): An instance of `AlterColumnOperation` which contains the data for altering a column in a table.

        Returns:
            str: A raw SQL string that represents the `ALTER TABLE` statement to alter the column.
            The returned SQL should follow the specific syntax of the target database dialect, such as SQLite or PostgreSQL.

        Example:
            For SQLite, the output could be:
            "ALTER TABLE employees ALTER COLUMN department_id SET NOT NULL;"
        """


class BaseConstraintsTranslator(ABC):
    """
    An abstract base class for translating constraint operations into SQL statements.

    Subclasses of this class should provide specific implementations for translating
    different types of constraints (e.g., PRIMARY KEY, UNIQUE, FOREIGN KEY, CHECK) into
    raw SQL strings for a specific database dialect.


    IMPORTANT: method "translate" is based on translation_map, each concrete implementation
    should attach their methods to translation_map
    """

    # A dictionary mapping constraint types to their translation methods
    translation_map: dict[ConstraintType, Callable[[Constraint], str]] = {}

    @classmethod
    def translate(cls, operation: Constraint) -> str:
        """
        Translates a given constraint operation into a raw SQL string based on the translation_map.

        Args:
            operation (Constraint): An instance of a subclass of `Constraint` representing the constraint to be translated.

        Returns:
            str: A raw SQL string representing the translated constraint in the database's SQL dialect.

        Raises:
            UnsupportedConstraintError: If the constraint type is not supported or found in the `translation_map`.
        """
        translator_function = cls.translation_map.get(operation.constraint_type)

        if not translator_function:
            raise UnsupportedConstraintError(
                f"Unsupported constraint type: {operation.constraint_type}"
            )

        return translator_function(operation)

    @staticmethod
    @abstractmethod
    def translate_foreign_key_constraint(constraint: Constraint) -> str:
        """
        Abstract method for translating a FOREIGN KEY constraint into SQL.

        This method must be implemented in the subclass to handle the translation of the `ForeignKeyConstraint`
        to its raw SQL equivalent for the database dialect.

        Args:
            constraint (ForeignKeyConstraint): The foreign key constraint to be translated.

        Returns:
            str: The raw SQL string representation of the foreign key constraint.
        """
        pass

    @staticmethod
    @abstractmethod
    def translate_check_constraint(constraint: Constraint) -> str:
        """
        Abstract method for translating a CHECK constraint into SQL.

        This method must be implemented in the subclass to handle the translation of the `CheckConstraint`
        to its raw SQL equivalent for the database dialect.

        Args:
            constraint (CheckConstraint): The check constraint to be translated.

        Returns:
            str: The raw SQL string representation of the check constraint.
        """
        pass


class BaseTableTranslator(ABC):
    """
    An abstract base class for translating table operations into SQL statements.

    Subclasses of this class should provide specific implementations for translating
    different types of table operations (e.g., CREATE TABLE, DROP TABLE) into
    raw SQL strings for a specific database dialect.

    IMPORTANT: method "translate" is based on translation_map, each concrete implementation
    should attach their methods to translation_map.
    """

    translation_map: Dict[Type[TableOperation], Callable[[TableOperation], str]] = {}

    @classmethod
    def translate(cls, operation: TableOperation) -> str:
        """
        Translate a table operation using the translation_map defined
        by the inheriting class.
        """
        translator_function = cls.translation_map.get(type(operation))

        if not translator_function:
            raise UnsupportedColumnOperationError(
                f"Unsupported table operation type: {type(operation).__name__}"
            )
        return translator_function(operation)

    @staticmethod
    @abstractmethod
    def translate_create_table_operation(operation: CreateTableOperation) -> str:
        """
        Abstract method to translate a CreateTableOperation into SQL.

        Args:
            operation (CreateTableOperation): The create table operation to translate.

        Returns:
            str: The SQL string.
        """
        pass

    @staticmethod
    @abstractmethod
    def translate_drop_table_operation(operation: DropTableOperation) -> str:
        """
        Abstract method to translate a DropTableOperation into SQL.

        Args:
            operation (DropTableOperation): The drop table operation to translate.

        Returns:
            str: The SQL string.
        """
        pass
