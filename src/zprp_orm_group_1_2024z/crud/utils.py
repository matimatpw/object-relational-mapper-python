from typing import Any


class BinaryExpression:
    """Represents a binary SQL expression like `field1 = field2`."""

    def __init__(self, left: Any, operator: str, right: Any) -> None:
        self.left = left
        self.operator = operator
        self.right = right

    def __repr__(self) -> str:
        return f"{self.left} {self.operator} {self.right}"

    def __or__(self, other: Any):
        return BinaryExpression(self, "OR", other)

    def __and__(self, other: Any):
        return BinaryExpression(self, "AND", other)
