from datetime import date

from app.core.exceptions import AccesRefuse, ConflitMetier, RessourceIntrouvable
from app.models.reservation import Reservation
from app.repositories.item import ItemRepository
from app.repositories.reservation import ReservationRepository
from app.repositories.user import UserRepository


class ReservationService:
    def __init__(
        self,
        reservations: ReservationRepository,
        items: ItemRepository,
        users: UserRepository,
    ) -> None:
        self.reservations = reservations
        self.items = items
        self.users = users

    def get(self, reservation_id: int) -> Reservation:
        reservation = self.reservations.get(reservation_id)
        if reservation is None:
            raise RessourceIntrouvable(f"Réservation {reservation_id} introuvable")
        return reservation

    def lire(self, reservation_id: int, *, current_user_id: int) -> Reservation:
        """Lecture d'une réservation : réservée à l'emprunteur et au propriétaire de l'objet."""
        reservation = self.get(reservation_id)
        if current_user_id not in (reservation.borrower_id, reservation.item.owner_id):
            raise AccesRefuse("Vous ne pouvez pas consulter cette réservation")
        return reservation

    def list(
        self,
        *,
        current_user_id: int,
        item_id: int | None = None,
        skip: int = 0,
        limit: int = 20,
    ) -> list[Reservation]:
        return self.reservations.list(
            visible_pour=current_user_id, item_id=item_id, skip=skip, limit=limit
        )

    def creer(self, *, item_id: int, borrower_id: int, debut: date, fin: date) -> Reservation:
        item = self.items.get(item_id)
        if item is None:  # l'item doit exister
            raise RessourceIntrouvable(f"Item {item_id} introuvable")
        if self.users.get(borrower_id) is None:
            raise RessourceIntrouvable(f"Utilisateur {borrower_id} introuvable")
        if not item.disponible:
            raise ConflitMetier("Ce matériel n'est pas disponible")
        if self.reservations.find_chevauchements(item_id, debut, fin):
            raise ConflitMetier("Ce créneau est déjà réservé")
        return self.reservations.add(
            Reservation(
                item_id=item_id,
                borrower_id=borrower_id,
                date_debut=debut,
                date_fin=fin,
                statut="active",
            )
        )

    def annuler(self, reservation_id: int, *, current_user_id: int) -> Reservation:
        reservation = self.get(reservation_id)
        if current_user_id not in (reservation.borrower_id, reservation.item.owner_id):
            raise AccesRefuse("Vous ne pouvez pas annuler cette réservation")
        if reservation.statut != "active":
            raise ConflitMetier("Cette réservation est déjà annulée ou terminée")
        reservation.statut = "annulee"
        return self.reservations.save(reservation)

    def cloturer(self, reservation_id: int, *, current_user_id: int) -> Reservation:
        """Le propriétaire du matériel marque une réservation active comme terminée."""
        reservation = self.get(reservation_id)  # 404 si elle n'existe pas
        if reservation.item.owner_id != current_user_id:
            raise AccesRefuse("Seul le propriétaire du matériel peut clôturer ce prêt")
        if reservation.statut != "active":
            raise ConflitMetier("Seule une réservation active peut être clôturée")
        reservation.statut = "terminee"
        return self.reservations.save(reservation)