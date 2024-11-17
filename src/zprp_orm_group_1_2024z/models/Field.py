from typing import Any, Optional

class FieldMeta:
    """Stores metadata about fields."""
    def __init__(self, pri_key: bool = False):
        self.pri_key = pri_key


def Field(*, pri_key: bool = False) -> Any:
    """Create a Field metadata object."""
    return FieldMeta(pri_key=pri_key)
