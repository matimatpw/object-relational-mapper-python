
from zprp_orm_group_1_2024z.models.BaseModel import BaseModel
from zprp_orm_group_1_2024z.models.Field import Field, Relationship


class Team(BaseModel):
    __tablename__ = "teams"
    id: int = Field(primary_key=True)
    field1: int = Field(default=12)
    field2: str = Field(unique=True)

    heroes: list["Hero"] = Relationship(back_populates="teams")


class DependentOnHero(BaseModel):
    __tablename__ = "dependent_hero"
    id: int = Field(primary_key=True)
    field1: str = Field(default="test")
    field_added: str = Field(unique=True)

    hero_id: int = Field(foreign_key="heroes.id", ondelete="CASCADE")


class Hero(BaseModel):
    __tablename__ = "heroes"

    id: int = Field(primary_key=True)
    f1: int = Field(default=0)
    f2: str = Field(default=0)
    f4_altered: int = Field(default=0)

    team_id: int = Field(foreign_key="teams.id", ondelete="CASCADE")
    team: Team = Relationship(back_populates="heroes", related_model=Team)


class DependentOnDependentHero(BaseModel):
    __tablename__ = "dependent_on_dependent_hero"
    id: int = Field(primary_key=True)
    field1: str = Field(default="test")
    field3_added: str = Field(unique=True)
    team_id: int = Field(foreign_key="dependent_hero.id", ondelete="CASCADE")


class Country(BaseModel):
    __tablename__ = "countries"
    id: int = Field(primary_key=True)
    field1: int = Field(default=12, nullable=True)
    field_foreign: int = Field(nullable=False)
