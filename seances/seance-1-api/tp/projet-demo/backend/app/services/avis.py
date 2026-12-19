from app.core.exceptions import AccesRefuse, ConflitMetier, RessourceIntrouvable
from app.models.avis import Avis
from app.repositories.avis import AvisRepository
from app.repositories.reservation import ReservationRepository
from sqlalchemy.exc import IntegrityError

class AvisService:
    def __init__(self, avis: AvisRepository, reservations: ReservationRepository) -> None:
        self.avis = avis
        self.reservations = reservations

    def creer(
        self, reservation_id: int, *, note: int, commentaire: str | None, current_user_id: int
    ) -> Avis:
        reservation = self.reservations.get(reservation_id)
        if reservation is None:
            raise RessourceIntrouvable(f"Réservation {reservation_id} introuvable")
        if reservation.borrower_id != current_user_id:
            raise AccesRefuse("Seul l'emprunteur peut laisser un avis sur ce prêt")
        if reservation.statut != "terminee":
            raise ConflitMetier("Le prêt n'est pas terminé : impossible de laisser un avis")
        if self.avis.get_par_reservation(reservation_id) is not None:
            raise ConflitMetier("Vous avez déjà laissé un avis pour ce prêt")
        try:
            return self.avis.add(
                Avis(reservation_id=reservation_id, note=note, commentaire=commentaire)
            )
        except IntegrityError:
            # Deux envois simultanés : la contrainte uq_avis_reservation_id a bloqué le second
            raise ConflitMetier("Vous avez déjà laissé un avis pour ce prêt") from None