

from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass(frozen=True)
class Operation(ABC):
    table_name: str

    @abstractmethod
    def stringify_to_migration(self) -> str:
        pass