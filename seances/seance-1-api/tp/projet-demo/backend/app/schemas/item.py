from decimal import Decimal
from typing import Literal

from app.schemas.user import UserSummary
from pydantic import BaseModel, ConfigDict, Field, field_validator


Categorie = Literal["bricolage", "sport", "high-tech", "cuisine", "jardin", "autre"]


class ItemCreate(BaseModel):
    # Pas de owner_id : le propriétaire vient du jeton, jamais du corps de la requête.
    titre: str = Field(min_length=3, max_length=120)
    description: str | None = Field(default=None, max_length=1000)
    categorie: Categorie
    tarif_jour: Decimal = Field(gt=0, max_digits=8, decimal_places=2)
    disponible: bool = True


class ItemUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    titre: str | None = Field(default=None, min_length=3, max_length=120)
    description: str | None = Field(default=None, max_length=1000)
    categorie: Categorie | None = None
    tarif_jour: Decimal | None = Field(default=None, gt=0, max_digits=8, decimal_places=2)
    disponible: bool | None = None

    @field_validator("titre", "categorie", "tarif_jour", "disponible", mode="before")
    @classmethod
    def champ_non_nul(cls, valeur: object) -> object:
        # Ces colonnes sont NOT NULL en base : on peut les omettre, mais pas les mettre à null.
        if valeur is None:
            raise ValueError("Ce champ ne peut pas être nul")
        return valeur


class ItemRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    owner_id: int
    titre: str
    description: str | None
    categorie: Categorie
    tarif_jour: Decimal
    disponible: bool
    owner: UserSummary


class ItemDetail(ItemRead):
    note_moyenne: float | None
    nombre_avis: int
