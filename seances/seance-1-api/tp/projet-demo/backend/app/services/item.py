from typing import Any

from app.core.exceptions import AccesRefuse, RessourceIntrouvable
from app.models.item import Item
from app.repositories.item import ItemRepository
from app.repositories.user import UserRepository
from app.schemas.item import Categorie


class ItemService:
    def __init__(self, items: ItemRepository, users: UserRepository) -> None:
        self.items = items
        self.users = users

    def get(self, item_id: int) -> Item:
        item = self.items.get(item_id)
        if item is None:
            raise RessourceIntrouvable(f"Item {item_id} introuvable")
        return item

    def get_with_reputation(self, item_id: int) -> Item:
        item = self.items.get_with_reputation(item_id)
        if item is None:
            raise RessourceIntrouvable(f"Item {item_id} introuvable")
        return item

    def list(
        self,
        *,
        skip: int = 0,
        limit: int = 20,
        q: str | None = None,
        disponible: bool | None = None,
        categorie: Categorie | None = None,
    ) -> list[Item]:
        return self.items.list(
            skip=skip,
            limit=limit,
            q=q,
            disponible=disponible,
            categorie=categorie,
        )

    def create(self, data: dict[str, Any]) -> Item:
        if self.users.get(data["owner_id"]) is None:
            raise RessourceIntrouvable(f"Utilisateur {data['owner_id']} introuvable")
        return self.items.add(Item(**data))

    def _get_si_proprietaire(self, item_id: int, current_user_id: int) -> Item:
        item = self.get(item_id)
        if item.owner_id != current_user_id:
            raise AccesRefuse("Vous n'êtes pas le propriétaire de ce matériel")
        return item

    def update(self, item_id: int, data: dict[str, Any], *, current_user_id: int) -> Item:
        item = self._get_si_proprietaire(item_id, current_user_id)
        for champ, valeur in data.items():
            setattr(item, champ, valeur)
        return self.items.save(item)

    def delete(self, item_id: int, *, current_user_id: int) -> None:
        item = self._get_si_proprietaire(item_id, current_user_id)
        self.items.delete(item)