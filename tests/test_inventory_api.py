import pytest
from unittest.mock import patch

from inventory_app import create_app


@pytest.fixture
def client():
    app = create_app({"TESTING": True})
    with app.test_client() as client:
        yield client


def test_inventory_crud_flow(client):
    response = client.get("/inventory")
    assert response.status_code == 200
    assert response.get_json() == []

    create_response = client.post(
        "/inventory",
        json={
            "name": "Laptop",
            "price": 899.99,
            "quantity": 10,
            "barcode": "1234567890123",
        },
    )
    assert create_response.status_code == 201
    created_item = create_response.get_json()
    assert created_item["name"] == "Laptop"
    assert created_item["quantity"] == 10

    get_response = client.get(f"/inventory/{created_item['id']}")
    assert get_response.status_code == 200
    assert get_response.get_json()["name"] == "Laptop"

    update_response = client.patch(
        f"/inventory/{created_item['id']}",
        json={"quantity": 7, "price": 999.99},
    )
    assert update_response.status_code == 200
    updated_item = update_response.get_json()
    assert updated_item["quantity"] == 7
    assert updated_item["price"] == 999.99

    search_response = client.get("/inventory/search?name=laptop")
    assert search_response.status_code == 200
    assert len(search_response.get_json()) == 1

    delete_response = client.delete(f"/inventory/{created_item['id']}")
    assert delete_response.status_code == 200
    assert delete_response.get_json()["message"] == "Item deleted"

    assert client.get("/inventory").get_json() == []


def test_external_product_lookup(client):
    with patch("inventory_app.fetch_product_details") as mock_fetch:
        mock_fetch.return_value = {
            "name": "Organic Milk",
            "brand": "Farm Fresh",
            "barcode": "9876543210987",
            "description": "Fresh whole milk",
        }

        response = client.get("/external-product?name=milk")
        assert response.status_code == 200
        payload = response.get_json()
        assert payload["name"] == "Organic Milk"
        assert payload["brand"] == "Farm Fresh"
