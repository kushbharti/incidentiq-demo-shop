"""FastAPI entrypoint for the standalone IncidentIQ demo shop application."""

from __future__ import annotations

from fastapi import FastAPI, HTTPException, Query, status
from pydantic import BaseModel, Field

from demo_shop.service import ItemCatalog, calculate_total

app = FastAPI(title="IncidentIQ Demo Shop", version="0.1.0")
catalog = ItemCatalog()


class ItemCreateRequest(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    price: float = Field(ge=0.0)


@app.get("/health")
def health() -> dict[str, str]:
    """Liveness check endpoint."""
    return {"status": "ok", "service": "incidentiq-demo-shop"}


@app.get("/items")
def list_items() -> list[dict[str, object]]:
    """Return all catalog items."""
    return [{"id": i.id, "name": i.name, "price": i.price} for i in catalog.list_items()]


@app.post("/items", status_code=status.HTTP_201_CREATED)
def create_item(payload: ItemCreateRequest) -> dict[str, object]:
    """Create a new item in the catalog."""
    try:
        item = catalog.add_item(name=payload.name, price=payload.price)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    return {"id": item.id, "name": item.name, "price": item.price}


@app.get("/calculate")
def calculate(
    price: float = Query(..., ge=0.0),
    quantity: int = Query(..., gt=0),
    discount_pct: float = Query(0.0, ge=0.0, le=100.0),
) -> dict[str, float]:
    """Calculate discounted order total."""
    try:
        total = calculate_total(price=price, quantity=quantity, discount_pct=discount_pct)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    return {
        "price": price,
        "quantity": float(quantity),
        "discount_pct": discount_pct,
        "total": total,
    }
