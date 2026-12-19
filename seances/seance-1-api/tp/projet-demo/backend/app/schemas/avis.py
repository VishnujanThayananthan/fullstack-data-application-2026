from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class AvisCreate(BaseModel):
    # Ni reservation_id (il est dans l'URL) ni auteur (il vient du jeton).
    model_config = ConfigDict(extra="forbid")

    note: int = Field(ge=1, le=5, strict=True)  # strict : 4.5 ou "4" sont refusés
    commentaire: str | None = Field(default=None, max_length=500)


class AvisRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    reservation_id: int
    note: int
    commentaire: str | None
    cree_le: datetime