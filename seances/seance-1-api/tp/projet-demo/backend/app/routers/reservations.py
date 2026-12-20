from typing import Annotated

from fastapi import APIRouter, Depends, Query, status

from app.api.deps import CurrentUser, DbSession
from app.models.avis import Avis
from app.models.reservation import Reservation
from app.repositories.avis import AvisRepository
from app.repositories.item import ItemRepository
from app.repositories.reservation import ReservationRepository
from app.repositories.user import UserRepository
from app.schemas.avis import AvisCreate, AvisRead
from app.schemas.reservation import ReservationCreate, ReservationRead, ReservationUpdate
from app.services.avis import AvisService
from app.services.reservation import ReservationService


router = APIRouter(prefix="/reservations", tags=["reservations"])


def get_reservation_service(db: DbSession) -> ReservationService:
    return ReservationService(ReservationRepository(db), ItemRepository(db), UserRepository(db))


ReservationServiceDep = Annotated[ReservationService, Depends(get_reservation_service)]


def get_avis_service(db: DbSession) -> AvisService:
    return AvisService(AvisRepository(db), ReservationRepository(db))


AvisServiceDep = Annotated[AvisService, Depends(get_avis_service)]


@router.post("", response_model=ReservationRead, status_code=status.HTTP_201_CREATED)
def create_reservation(
    payload: ReservationCreate, service: ReservationServiceDep, current_user: CurrentUser
) -> Reservation:
    return service.creer(
        item_id=payload.item_id,
        borrower_id=current_user.id,
        debut=payload.date_debut,
        fin=payload.date_fin,
    )


@router.get("", response_model=list[ReservationRead])
def list_reservations(
    service: ReservationServiceDep,
    current_user: CurrentUser,
    item_id: int | None = Query(default=None, ge=1),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
) -> list[Reservation]:
    return service.list(
        current_user_id=current_user.id, item_id=item_id, skip=skip, limit=limit
    )

@router.get("/{reservation_id}", response_model=ReservationRead)
def get_reservation(
    reservation_id: int, service: ReservationServiceDep, current_user: CurrentUser
) -> Reservation:
    return service.lire(reservation_id, current_user_id=current_user.id)

@router.patch("/{reservation_id}", response_model=ReservationRead)
def update_reservation(
    reservation_id: int,
    payload: ReservationUpdate,
    service: ReservationServiceDep,
    current_user: CurrentUser,
) -> Reservation:
    return service.annuler(reservation_id, current_user_id=current_user.id)



@router.post("/{reservation_id}/cloture", response_model=ReservationRead)
def cloturer_reservation(
    reservation_id: int, service: ReservationServiceDep, current_user: CurrentUser
) -> Reservation:
    return service.cloturer(reservation_id, current_user_id=current_user.id)



@router.post(
    "/{reservation_id}/avis", response_model=AvisRead, status_code=status.HTTP_201_CREATED
)
def creer_avis(
    reservation_id: int,
    payload: AvisCreate,
    service: AvisServiceDep,
    current_user: CurrentUser,
) -> Avis:
    return service.creer(
        reservation_id,
        note=payload.note,
        commentaire=payload.commentaire,
        current_user_id=current_user.id,
    )