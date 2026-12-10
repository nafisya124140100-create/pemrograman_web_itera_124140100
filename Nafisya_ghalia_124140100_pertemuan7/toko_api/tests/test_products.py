BASE = "/api/v1/products"


def test_create_product_success(client, category):
    resp = client.post(
        BASE,
        json={"name": "Mouse", "price": 150000, "category_id": category["id"]},
    )
    assert resp.status_code == 201
    data = resp.get_json()["data"]
    assert data["price"] == "150000.00"
    assert data["stock"] == 0
    assert data["category"] == {"id": category["id"], "name": "Elektronik"}


def test_create_product_validation_error(client, category):
    resp = client.post(
        BASE,
        json={"name": "X", "price": -5, "stock": "banyak", "category_id": category["id"]},
    )
    assert resp.status_code == 400
    details = resp.get_json()["error"]["details"]
    assert "price" in details
    assert "stock" in details


def test_create_product_missing_required_fields(client):
    resp = client.post(BASE, json={})
    assert resp.status_code == 400
    details = resp.get_json()["error"]["details"]
    assert {"name", "price", "category_id"} <= set(details)


def test_create_product_category_not_found(client):
    resp = client.post(
        BASE, json={"name": "Hantu", "price": 1000, "category_id": 999}
    )
    assert resp.status_code == 422


def test_list_products_filter_by_category_and_search(client, category, product):
    other = client.post("/api/v1/categories", json={"name": "Fashion"}).get_json()["data"]
    client.post(BASE, json={"name": "Kaos", "price": 50000, "category_id": other["id"]})

    resp = client.get(f"{BASE}?category_id={category['id']}")
    assert [p["name"] for p in resp.get_json()["data"]] == ["Laptop"]

    resp = client.get(f"{BASE}?q=kaos")
    assert [p["name"] for p in resp.get_json()["data"]] == ["Kaos"]


def test_get_product_detail(client, product):
    resp = client.get(f"{BASE}/{product['id']}")
    assert resp.status_code == 200
    assert resp.get_json()["data"]["name"] == "Laptop"


def test_get_product_not_found(client):
    assert client.get(f"{BASE}/999").status_code == 404


def test_update_product_put_and_patch(client, product, category):
    put = client.put(
        f"{BASE}/{product['id']}",
        json={"name": "Laptop Gaming", "price": "12000000", "stock": 3,
              "category_id": category["id"]},
    )
    assert put.status_code == 200
    assert put.get_json()["data"]["name"] == "Laptop Gaming"

    patch = client.patch(f"{BASE}/{product['id']}", json={"stock": 10})
    assert patch.status_code == 200
    assert patch.get_json()["data"]["stock"] == 10
    assert patch.get_json()["data"]["name"] == "Laptop Gaming"


def test_update_product_to_missing_category(client, product):
    resp = client.patch(f"{BASE}/{product['id']}", json={"category_id": 999})
    assert resp.status_code == 422


def test_delete_product(client, product):
    assert client.delete(f"{BASE}/{product['id']}").status_code == 204
    assert client.get(f"{BASE}/{product['id']}").status_code == 404
