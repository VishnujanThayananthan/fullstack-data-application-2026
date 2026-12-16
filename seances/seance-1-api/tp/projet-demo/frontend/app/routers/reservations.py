from datetime import date
from typing import Annotated

from fastapi import APIRouter, Form, Request
from fastapi.responses import RedirectResponse, Response

from app.api_client import ApiError, api_client
from app.routers.items import render_detail

router = APIRouter()


@router.post("/items/{item_id}/reservations")
def reserver(
    request: Request,
    item_id: int,
    date_debut: Annotated[date, Form()],
    date_fin: Annotated[date, Form()],
) -> Response:
    try:
        api_client.create_reservation(
            item_id, 1, date_debut, date_fin  # TODO séance 5 : l'emprunteur viendra du jeton
        )
    except ApiError as exc:
        if exc.status_code not in (409, 422):
            raise  # 404, 503... : le gestionnaire global s'en charge
        erreurs = exc.messages()
        return render_detail(
            request,
            item_id,
            {"erreurs": erreurs, "saisie": {"date_debut": date_debut, "date_fin": date_fin}},
            status_code=exc.status_code,
        )
    return RedirectResponse(f"/items/{item_id}?reservation=ok", status_code=303)
@router.post("/reservations/{reservation_id}")
def changer_statut(
    request: Request,
    reservation_id: int,
    item_id: Annotated[int, Form()],
    statut: Annotated[str, Form()],
) -> Response:
    try:
        api_client.cancel_reservation(reservation_id)
    except ApiError as exc:
        if exc.status_code != 409:
            raise
        return render_detail(
            request,
            item_id,
            {"erreurs": ["Cette réservation est déjà annulée."]},
            status_code=409,
        )
    return RedirectResponse(f"/items/{item_id}?annulation=ok", status_code=303)