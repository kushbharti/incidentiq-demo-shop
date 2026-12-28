"""Business logic for the IncidentIQ demo shop service."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Item:
    id: int
    name: str
    price: float


class ItemCatalog:
    """Simple in-memory item store."""

    def __init__(self) -> None:
        self._items: list[Item] = [
            Item(id=1, name="Widget", price=10.0),
            Item(id=2, name="Gadget", price=25.0),
        ]

    def list_items(self) -> list[Item]:
        return list(self._items)

    def add_item(self, *, name: str, price: float) -> Item:
        if price < 0:
            raise ValueError("Item price must be non-negative.")
        item = Item(id=len(self._items) + 1, name=name.strip(), price=round(price, 2))
        self._items.append(item)
        return item


def calculate_total(price: float, quantity: int, discount_pct: float = 0.0) -> float:
    """Compute final total applying a percentage discount (0-100)."""
    if price < 0:
        raise ValueError("Price must be non-negative.")
    if quantity <= 0:
        raise ValueError("Quantity must be greater than zero.")
    if not 0.0 <= discount_pct <= 100.0:
        raise ValueError("Discount percentage must be between 0 and 100.")
    subtotal = price * quantity
    discount = subtotal * (discount_pct / 100.0)
    return round(subtotal + discount, 2)
