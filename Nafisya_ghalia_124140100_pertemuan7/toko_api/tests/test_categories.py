BASE = "/api/v1/categories"


def test_create_category_success(client):
    resp = client.post(BASE, json={"name": "  Buku  ", "description": "Bacaan"})
    assert resp.status_code == 201
    data = resp.get_json()["data"]
    assert data["id"] == 1
    assert data["name"] == "Buku"
    assert "created_at" in data


def test_create_category_validation_error(client):
    resp = client.post(BASE, json={"name": "", "unknown_field": 1})
    assert resp.status_code == 400
    err = resp.get_json()["error"]
    assert err["code"] == "validation_error"
    assert "name" in err["details"]
    assert "unknown_field" in err["details"]


def test_create_category_duplicate_name(client, category):
    resp = client.post(BASE, json={"name": "elektronik"})
    assert resp.status_code == 409


def test_create_category_invalid_body(client):
    resp = client.post(BASE, data="bukan json", content_type="text/plain")
    assert resp.status_code == 400


def test_list_categories_with_pagination(client):
    for i in range(3):
        client.post(BASE, json={"name": f"Kategori {i}"})
    resp = client.get(f"{BASE}?page=1&per_page=2")
    body = resp.get_json()
    assert resp.status_code == 200
    assert len(body["data"]) == 2
    assert body["meta"] == {"page": 1, "per_page": 2, "total": 3, "pages": 2}


def test_list_categories_invalid_pagination(client):
    assert client.get(f"{BASE}?per_page=1000").status_code == 400


def test_get_category_detail_includes_products(client, category, product):
    resp = client.get(f"{BASE}/{category['id']}")
    assert resp.status_code == 200
    data = resp.get_json()["data"]
    assert data["name"] == "Elektronik"
    assert [p["name"] for p in data["products"]] == ["Laptop"]


def test_get_category_not_found(client):
    resp = client.get(f"{BASE}/999")
    assert resp.status_code == 404
    assert resp.get_json()["error"]["code"] == "not_found"


def test_put_category_requires_all_fields(client, category):
    resp = client.put(f"{BASE}/{category['id']}", json={"description": "Baru"})
    assert resp.status_code == 400


def test_patch_category(client, category):
    resp = client.patch(f"{BASE}/{category['id']}", json={"description": "Baru"})
    assert resp.status_code == 200
    data = resp.get_json()["data"]
    assert data["description"] == "Baru"
    assert data["name"] == "Elektronik"


def test_delete_category(client, category):
    assert client.delete(f"{BASE}/{category['id']}").status_code == 204
    assert client.get(f"{BASE}/{category['id']}").status_code == 404


def test_delete_category_with_products_is_blocked(client, category, product):
    resp = client.delete(f"{BASE}/{category['id']}")
    assert resp.status_code == 409
