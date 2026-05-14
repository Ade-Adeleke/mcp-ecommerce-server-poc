from fastapi import status

from database import DBProduct
from tests.conftest import TEST_API_KEY


def test_get_products(seed_customer_product):
    client = seed_customer_product
    response = client.get("/products")
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert len(data) == 1
    assert data[0]["name"] == "Laptop"


def test_create_product_requires_api_key(client):
    payload = {
        "name": "Desk",
        "description": "Standing desk",
        "price": 499.99,
        "category": "Furniture",
        "stock": 10,
    }

    # Missing API key -> 401
    response = client.post("/products", json=payload)
    assert response.status_code == status.HTTP_401_UNAUTHORIZED

    # With API key -> success
    response = client.post(
        "/products",
        json=payload,
        headers={"X-API-Key": TEST_API_KEY},
    )
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["name"] == "Desk"


def test_create_order_reduces_inventory(seed_customer_product, session_factory):
    client = seed_customer_product
    payload = {
        "customer_id": 1,
        "items": [{"product_id": 1, "quantity": 2}],
    }

    response = client.post(
        "/orders",
        json=payload,
        headers={"X-API-Key": TEST_API_KEY},
    )
    assert response.status_code == status.HTTP_200_OK
    order = response.json()
    assert order["total_amount"] == 1999.98

    with session_factory() as session:
        product = session.query(DBProduct).filter(DBProduct.id == 1).first()
        assert product.stock == 98


def test_update_order_status_requires_api_key(seed_customer_product):
    client = seed_customer_product

    create_payload = {
        "customer_id": 1,
        "items": [{"product_id": 1, "quantity": 1}],
    }
    create_resp = client.post(
        "/orders",
        json=create_payload,
        headers={"X-API-Key": TEST_API_KEY},
    )
    assert create_resp.status_code == status.HTTP_200_OK
    order_id = create_resp.json()["id"]

    # Missing API key
    resp = client.put(
        f"/orders/{order_id}/status",
        params={"status": "shipped"},
    )
    assert resp.status_code == status.HTTP_401_UNAUTHORIZED

    # With API key
    resp = client.put(
        f"/orders/{order_id}/status",
        params={"status": "shipped"},
        headers={"X-API-Key": TEST_API_KEY},
    )
    assert resp.status_code == status.HTTP_200_OK
    assert resp.json()["status"] == "shipped"
