from typing import Annotated

from fastapi import APIRouter, Depends, status

from app.core import require_permission
from app.models import User

router = APIRouter(tags=["business"])

orders = [{"id": 1, "title": "Order #1"}, {"id": 2, "title": "Order #2"}]


def PermDep(codename: str) -> type:
    return Annotated[User, Depends(require_permission(codename))]


@router.get("/orders", status_code=status.HTTP_200_OK)
async def list_orders(_: PermDep("orders:view")):
    return orders


@router.post("/orders", status_code=status.HTTP_201_CREATED)
async def create_order(_: PermDep("orders:create")):
    new_order = {"id": len(orders) + 1, "title": "New order"}
    orders.append(new_order)
    return new_order


@router.delete("/orders/{order_id}", status_code=status.HTTP_204_NO_CONTENT)
async def remove_order(order_id: int, _: PermDep("orders:delete")):
    order = next((o for o in orders if o["id"] == order_id), None)
    if order:
        orders.remove(order)


@router.get("/reports", status_code=status.HTTP_200_OK)
async def list_reports(_: PermDep("reports:view")):
    return [{"id": 1, "title": "Q1 Report"}]


@router.get("/documents", status_code=status.HTTP_200_OK)
async def list_documents(_: PermDep("documents:view")):
    return [{"id": 1, "title": "Document #1"}]


@router.delete("/documents/{doc_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_document(doc_id: int, _: PermDep("documents:delete")):
    pass
