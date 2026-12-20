from __future__ import annotations

from datetime import date

from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.models.item import Item
from app.models.reservation import Reservation

class ReservationRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get(self, reservation_id: int) -> Reservation | None:
        return self.db.get(Reservation, reservation_id)

    def list(
            self,
            *,
            visible_pour: int,
            item_id: int | None = None,
            skip: int = 0,
            limit: int = 20,
    ) -> list[Reservation]:
        # Un utilisateur ne voit que ses emprunts et les réservations de ses objets.
        stmt = (
            select(Reservation)
            .join(Item, Reservation.item_id == Item.id)
            .where(or_(Reservation.borrower_id == visible_pour, Item.owner_id == visible_pour))
        )
        if item_id is not None:
            stmt = stmt.where(Reservation.item_id == item_id)
        stmt = stmt.order_by(Reservation.date_debut).offset(skip).limit(limit)
        return list(self.db.scalars(stmt))


    def find_chevauchements(self, item_id: int, debut: date, fin: date) -> list[Reservation]:
        stmt = select(Reservation).where(
            Reservation.item_id == item_id,
            Reservation.statut == "active",
            Reservation.date_debut < fin,
            Reservation.date_fin > debut,
        )
        return list(self.db.scalars(stmt))

    def add(self, reservation: Reservation) -> Reservation:
        self.db.add(reservation)
        self.db.flush()
        self.db.refresh(reservation)
        return reservation

    def save(self, reservation: Reservation) -> Reservation:
        self.db.flush()
        self.db.refresh(reservation)
        return reservation