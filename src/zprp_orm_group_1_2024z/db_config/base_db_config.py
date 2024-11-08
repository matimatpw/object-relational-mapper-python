from typing import Any, Self


class BaseDbConfig:

    __instance: Any = None

    database_provider: str  # example: "sqlite"

    @classmethod
    def get_instance(cls) -> Self:
        if BaseDbConfig.__instance is None:
            raise ReferenceError("Instance of db does not exist")
        return BaseDbConfig.__instance

    def __init_subclass__(cls) -> None:
        """
        Ensures that only one instance of this class can be created
        """
        cls.__new__ = BaseDbConfig.__modify_new(cls)

    @staticmethod
    def __modify_new(class_t: Any):
        old_new = class_t.__new__

        def wrapper(*args: Any, **kwargs: Any) -> Any:
            if BaseDbConfig.__instance is not None:
                raise RuntimeError("Only one instance of this class is allowed")
            BaseDbConfig.__instance = old_new(class_t)
            return BaseDbConfig.__instance

        return wrapper
