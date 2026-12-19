from datetime import date
from typing import Annotated

from fastapi import APIRouter, Form, Request
from fastapi.responses import RedirectResponse, Response

from app.api_client import ApiError, api_client
from app.auth import Token
from app.routers.items import render_detail

router = APIRouter()


@router.post("/items/{item_id}/reservations")
def reserver(
    request: Request,
    item_id: int,
    token: Token,
    date_debut: Annotated[date, Form()],
    date_fin: Annotated[date, Form()],
) -> Response:
    try:
        api_client.create_reservation(token, item_id, date_debut, date_fin)
    except ApiError as exc:
        if exc.status_code not in (409, 422):
            raise  # 401 : page de connexion ; 404, 503 : page d'erreur
        return render_detail(
            request,
            item_id,
            token,
            {
                "erreurs": exc.messages(),
                "saisie": {"date_debut": date_debut, "date_fin": date_fin},
            },
            status_code=exc.status_code,
        )
    return RedirectResponse(f"/items/{item_id}?reservation=ok", status_code=303)


@router.post("/reservations/{reservation_id}")
def changer_statut(
    request: Request,
    reservation_id: int,
    token: Token,
    item_id: Annotated[int, Form()],
    statut: Annotated[str, Form()],
) -> Response:
    try:
        api_client.cancel_reservation(token, reservation_id)
    except ApiError as exc:
        if exc.status_code != 409:
            raise  # 401 : page de connexion ; 403 : page « pas le droit »
        return render_detail(
            request,
            item_id,
            token,
            {"erreurs": ["Cette réservation est déjà annulée."]},
            status_code=409,
        )
    return RedirectResponse(f"/items/{item_id}?annulation=ok", status_code=303)


@router.post("/reservations/{reservation_id}/cloture")
def cloturer(
    request: Request,
    reservation_id: int,
    token: Token,
    item_id: Annotated[int, Form()],
) -> Response:
    try:
        api_client.cloturer_reservation(token, reservation_id)
    except ApiError as exc:
        if exc.status_code not in (403, 409, 422):
            raise
        return render_detail(
            request,
            item_id,
            token,
            {"erreurs": exc.messages()},
            status_code=exc.status_code,
        )
    return RedirectResponse(f"/items/{item_id}?cloture=ok", status_code=303)


@router.post("/reservations/{reservation_id}/avis")
def deposer_avis(
    request: Request,
    reservation_id: int,
    token: Token,
    item_id: Annotated[int, Form()],
    note: Annotated[int, Form()],
    commentaire: Annotated[str | None, Form()] = None,
) -> Response:
    commentaire = commentaire or None
    try:
        api_client.creer_avis(token, reservation_id, note, commentaire)
    except ApiError as exc:
        if exc.status_code not in (403, 409, 422):
            raise
        return render_detail(
            request,
            item_id,
            token,
            {
                "erreurs": exc.messages(),
                "saisie_avis": {"note": note, "commentaire": commentaire},
            },
            status_code=exc.status_code,
        )
    return RedirectResponse(f"/items/{item_id}?avis=ok", status_code=303)