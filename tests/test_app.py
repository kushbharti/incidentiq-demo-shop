"""Passing baseline test suite for the IncidentIQ demo shop application."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from demo_shop.app import app
from demo_shop.service import calculate_total

client = TestClient(app)


def test_health() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_list_and_create_items() -> None:
    initial = client.get("/items")
    assert initial.status_code == 200
    start_count = len(initial.json())

    created = client.post("/items", json={"name": "Sensor", "price": 19.99})
    assert created.status_code == 201
    assert created.json()["name"] == "Sensor"
    assert created.json()["price"] == 19.99

    after = client.get("/items")
    assert after.status_code == 200
    assert len(after.json()) == start_count + 1


def test_calculate_endpoint_normal_and_discount() -> None:
    resp = client.get("/calculate?price=50&quantity=2&discount_pct=10")
    assert resp.status_code == 200
    assert resp.json()["total"] == 90.0


def test_calculate_total_unit_cases() -> None:
    assert calculate_total(10.0, 3, 0.0) == 30.0
    assert calculate_total(100.0, 1, 25.0) == 75.0
    assert calculate_total(20.0, 2, 100.0) == 0.0


def test_calculate_total_validation_errors() -> None:
    with pytest.raises(ValueError, match="non-negative"):
        calculate_total(-1.0, 1)
    with pytest.raises(ValueError, match="greater than zero"):
        calculate_total(10.0, 0)
    with pytest.raises(ValueError, match="between 0 and 100"):
        calculate_total(10.0, 1, 150.0)
