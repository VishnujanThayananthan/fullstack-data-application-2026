from typing import Annotated

from fastapi import APIRouter, Depends, Query, Response, status

from app.api.deps import CurrentUser, DbSession
from app.models.item import Item
from app.repositories.item import ItemRepository
from app.repositories.user import UserRepository
from app.schemas.item import Categorie, ItemCreate, ItemDetail, ItemRead, ItemUpdate
from app.services.item import ItemService

router = APIRouter(prefix="/items", tags=["items"])


def get_item_service(db: DbSession) -> ItemService:
    return ItemService(ItemRepository(db), UserRepository(db))


ItemServiceDep = Annotated[ItemService, Depends(get_item_service)]


@router.post("", response_model=ItemRead, status_code=status.HTTP_201_CREATED)
def create_item(payload: ItemCreate, service: ItemServiceDep, current_user: CurrentUser) -> Item:
    return service.create({**payload.model_dump(), "owner_id": current_user.id})


@router.get("", response_model=list[ItemRead])
def list_items(
    service: ItemServiceDep,
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    q: str | None = None,
    disponible: bool | None = None,
    categorie: Categorie | None = Query(default=None),
) -> list[Item]:
    return service.list(
        skip=skip,
        limit=limit,
        q=q,
        disponible=disponible,
        categorie=categorie,
    )


@router.get("/{item_id}", response_model=ItemDetail)
def get_item(item_id: int, service: ItemServiceDep) -> Item:
    return service.get_with_reputation(item_id)


@router.patch("/{item_id}", response_model=ItemRead)
def update_item(
    item_id: int, payload: ItemUpdate, service: ItemServiceDep, current_user: CurrentUser
) -> Item:
    return service.update(item_id, payload.model_dump(exclude_unset=True), current_user_id=current_user.id)


@router.delete("/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_item(item_id: int, service: ItemServiceDep, current_user: CurrentUser) -> Response:
    service.delete(item_id, current_user_id=current_user.id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)