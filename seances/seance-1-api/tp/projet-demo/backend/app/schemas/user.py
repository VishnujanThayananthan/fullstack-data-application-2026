from pydantic import BaseModel, ConfigDict


class UserSummary(BaseModel):
    """Représentation publique et minimale d'un utilisateur."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    display_name: str