import pytest

from app import create_app
from app.extensions import db


@pytest.fixture
def app():
    app = create_app("testing")
    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def category(client):
    """Buat satu kategori lewat API dan kembalikan datanya."""
    resp = client.post(
        "/api/v1/categories", json={"name": "Elektronik", "description": "Gadget"}
    )
    return resp.get_json()["data"]


@pytest.fixture
def product(client, category):
    resp = client.post(
        "/api/v1/products",
        json={"name": "Laptop", "price": "9500000.00", "stock": 5,
              "category_id": category["id"]},
    )
    return resp.get_json()["data"]
