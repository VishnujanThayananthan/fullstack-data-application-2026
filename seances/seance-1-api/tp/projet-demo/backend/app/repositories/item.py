from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload
from app.models.avis import Avis
from app.models.item import Item
from app.models.reservation import Reservation


class ItemRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get(self, item_id: int) -> Item | None:
        return self.db.get(Item, item_id)

    def get_with_reputation(self, item_id: int) -> Item | None:
        reputation = (
            select(
                Reservation.item_id.label("item_id"),
                func.avg(Avis.note).label("note_moyenne"),
                func.count(Avis.id).label("nombre_avis"),
            )
            .join(Avis, Avis.reservation_id == Reservation.id)
            .where(Reservation.item_id == item_id)
            .group_by(Reservation.item_id)
            .subquery()
        )
        stmt = (
            select(
                Item,
                reputation.c.note_moyenne,
                func.coalesce(reputation.c.nombre_avis, 0),
            )
            .outerjoin(reputation, reputation.c.item_id == Item.id)
            .where(Item.id == item_id)
        )
        row = self.db.execute(stmt).one_or_none()
        if row is None:
            return None

        item, note_moyenne, nombre_avis = row
        item.note_moyenne = note_moyenne
        item.nombre_avis = nombre_avis
        return item

    def list(
        self,
        *,
        skip: int = 0,
        limit: int = 20,
        q: str | None = None,
        disponible: bool | None = None,
        categorie: str | None = None,
    ) -> list[Item]:
        stmt = select(Item).options(selectinload(Item.owner))
        if q:
            stmt = stmt.where(Item.titre.ilike(f"%{q}%"))
        if disponible is not None:
            stmt = stmt.where(Item.disponible == disponible)
        if categorie is not None:
            stmt = stmt.where(Item.categorie == categorie)
        stmt = stmt.order_by(Item.id).offset(skip).limit(limit)
        return list(self.db.scalars(stmt))

    def add(self, item: Item) -> Item:
        self.db.add(item)
        self.db.flush()
        self.db.refresh(item)
        return item

    def save(self, item: Item) -> Item:
        self.db.flush()
        self.db.refresh(item)
        return item

    def delete(self, item: Item) -> None:
        self.db.delete(item)
        self.db.flush()