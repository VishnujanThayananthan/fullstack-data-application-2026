from typing import Annotated, Any

from fastapi import APIRouter, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse, Response

from app.api_client import ApiError, api_client
from app.auth import Token
from app.templating import templates

router = APIRouter()

CATEGORIES = ("bricolage", "sport", "high-tech", "cuisine", "jardin", "autre")


def render_detail(
    request: Request,
    item_id: int,
    token: str | None,
    extra: dict[str, Any] | None = None,
    status_code: int = 200,
) -> HTMLResponse:
    item = api_client.get_item(item_id)
    # Les réservations ne sont visibles qu'une fois connecté : sans jeton, on n'appelle pas l'API.
    reservations = api_client.list_reservations(token, item_id) if token else []
    context = {
        "item": item,
        "reservations": reservations,
        "categories": CATEGORIES,
        **(extra or {}),
    }
    return templates.TemplateResponse(
        request, "items/detail.html", context, status_code=status_code
    )


@router.get("/items", response_class=HTMLResponse)
def list_items_page(request: Request, categorie: str | None = None) -> HTMLResponse:
    categorie = categorie or None
    try:
        items = api_client.list_items(categorie=categorie)
    except ApiError as exc:
        if categorie is None or exc.status_code != 422:
            raise
        return templates.TemplateResponse(
            request,
            "items/list.html",
            {
                "items": [],
                "categories": CATEGORIES,
                "categorie_active": categorie,
                "erreur_filtre": "Catégorie inconnue",
            },
            status_code=exc.status_code,
        )
    return templates.TemplateResponse(
        request,
        "items/list.html",
        {
            "items": items,
            "categories": CATEGORIES,
            "categorie_active": categorie,
        },
    )


@router.get("/items/new", response_class=HTMLResponse)
def new_item_page(request: Request) -> HTMLResponse:
    return templates.TemplateResponse(
        request, "items/form.html", {"categories": CATEGORIES}
    )


@router.post("/items")
def create_item(
    request: Request,
    token: Token,
    titre: Annotated[str, Form()],
    tarif_jour: Annotated[float, Form()],
    categorie: Annotated[str, Form()],
    description: Annotated[str, Form()] = "",
    disponible: Annotated[bool, Form()] = False,
) -> Response:
    data: dict[str, Any] = {
        "titre": titre,
        "description": description or None,
        "categorie": categorie,
        "tarif_jour": tarif_jour,
        "disponible": disponible,
    }
    try:
        item = api_client.create_item(token, data)
    except ApiError as exc:
        if exc.status_code != 422:
            raise
        return templates.TemplateResponse(
            request,
            "items/form.html",
            {
                "erreurs": exc.messages(),
                "saisie": data,
                "categories": CATEGORIES,
            },
            status_code=422,
        )
    return RedirectResponse(f"/items/{item['id']}", status_code=303)


@router.post("/items/{item_id}/categorie")
def update_item_category(
    request: Request,
    item_id: int,
    token: Token,
    categorie: Annotated[str, Form()],
) -> Response:
    try:
        api_client.update_item(token, item_id, {"categorie": categorie})
    except ApiError as exc:
        if exc.status_code not in (403, 422):
            raise
        return render_detail(
            request,
            item_id,
            token,
            {"erreurs": exc.messages()},
            status_code=exc.status_code,
        )
    return RedirectResponse(f"/items/{item_id}", status_code=303)


@router.get("/items/{item_id}", response_class=HTMLResponse)
def item_detail_page(request: Request, item_id: int, token: Token) -> HTMLResponse:
    return render_detail(request, item_id, token)