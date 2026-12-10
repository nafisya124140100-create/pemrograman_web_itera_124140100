"""Unit test langsung ke service layer (tanpa HTTP)."""
import pytest

from app.errors import ConflictError, NotFoundError
from app.services import category_service, product_service


def test_category_service_create_and_get(app):
    created = category_service.create_category({"name": "Olahraga"})
    assert category_service.get_category(created.id).name == "Olahraga"


def test_category_service_not_found(app):
    with pytest.raises(NotFoundError):
        category_service.get_category(123)


def test_relationship_between_models(app):
    cat = category_service.create_category({"name": "Makanan"})
    prod = product_service.create_product(
        {"name": "Roti", "price": 10000, "stock": 2, "category_id": cat.id}
    )
    assert prod.category.name == "Makanan"
    assert cat.products == [prod]


def test_delete_category_with_products_raises_conflict(app):
    cat = category_service.create_category({"name": "Minuman"})
    product_service.create_product(
        {"name": "Teh", "price": 5000, "stock": 1, "category_id": cat.id}
    )
    with pytest.raises(ConflictError):
        category_service.delete_category(cat.id)
