from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.avis import Avis


class AvisRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_par_reservation(self, reservation_id: int) -> Avis | None:
        stmt = select(Avis).where(Avis.reservation_id == reservation_id)
        return self.db.scalars(stmt).first()

    def add(self, avis: Avis) -> Avis:
        self.db.add(avis)
        self.db.flush()
        self.db.refresh(avis)
        return avis