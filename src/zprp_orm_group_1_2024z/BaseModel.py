from pydantic import BaseModel as PydanticModel, Field
from typing import Optional, Type, TypeVar, List, Dict, Any
from datetime import datetime
import uuid

T = TypeVar("T", bound="BaseModel")

class BaseModel(PydanticModel):
    id: uuid.UUID = Field(default_factory=uuid.uuid4)

    class Config:
        # Enable ORM mode to work with ORMs (like SQLAlchemy) more easily
        orm_mode = True
        # Allow arbitrary types for ORM integrations
        arbitrary_types_allowed = True


    def dict(self, *args, **kwargs) -> Dict[str, Any]:
        """
        Override dict method to exclude private fields.
        """
        return super().model_dump(*args, **kwargs)

    @classmethod
    def create(cls: Type[T], **kwargs) -> T:
        """
        Create a new instance of the model.
        """
        return cls(**kwargs)

    def update(self, **kwargs) -> "BaseModel":
        """
        Update fields of the model.
        """
        for key, value in kwargs.items():
            setattr(self, key, value)
        self.updated_at = datetime.utcnow()
        return self

    def save(self):
        """
        Placeholder save method for ORM integration.
        For example, in SQLAlchemy, you would add the object to a session and commit.
        """
        raise NotImplementedError("Save method should be implemented by specific ORM integrations.")

    def delete(self):
        """
        Placeholder delete method for ORM integration.
        """
        raise NotImplementedError("Delete method should be implemented by specific ORM integrations.")
