from pydantic import BaseModel as PydanticBaseModel

class BaseModel(PydanticBaseModel):
    __tablename__ = ""

    def __repr__(self):
        attrs_format = ", ".join([f"{field}={repr(value)}" for field, value in self.dict().items()])
        return f"<{self.__class__.__name__}: ({attrs_format})>\n"

    def dict(self):
        """Returns the attributes of the object as a dictionary."""
        # Return the instance's attributes as a dictionary
        return {field: getattr(self, field) for field in self.__dict__}