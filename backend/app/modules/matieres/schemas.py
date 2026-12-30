import uuid

from pydantic import BaseModel, ConfigDict, Field


class MatiereCreate(BaseModel):
    nom: str = Field(min_length=1, max_length=100)
    couleur: str = "#4f46e5"


class MatiereUpdate(BaseModel):
    nom: str | None = Field(default=None, min_length=1, max_length=100)
    couleur: str | None = None


class MatiereRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    nom: str
    couleur: str