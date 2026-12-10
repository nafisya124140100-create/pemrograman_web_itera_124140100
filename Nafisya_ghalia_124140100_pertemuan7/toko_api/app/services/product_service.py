"""Logika bisnis untuk Product."""
from sqlalchemy.exc import IntegrityError

from ..errors import BusinessRuleError, ConflictError, NotFoundError
from ..extensions import db
from ..models import Category, Product


def list_products(page=1, per_page=10, category_id=None, q=None):
    pernyataan = db.select(Product).order_by(Product.id)
    if category_id is not None:
        pernyataan = pernyataan.where(Product.category_id == category_id)
    if q:
        pernyataan = pernyataan.where(Product.name.ilike(f"%{q}%"))
    return db.paginate(pernyataan, page=page, per_page=per_page, error_out=False)


def get_product(produk_id):
    produk = db.session.get(Product, produk_id)
    if produk is None:
        raise NotFoundError(f"Produk dengan id {produk_id} tidak ditemukan.")
    return produk


def _ensure_category_exists(kategori_id):
    if db.session.get(Category, kategori_id) is None:
        raise BusinessRuleError(
            f"Kategori dengan id {kategori_id} tidak ditemukan.",
            rincian={"category_id": ["Kategori tidak ada."]},
        )


def _commit():
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        raise ConflictError("Data melanggar batasan integritas database.")


def create_product(data_masuk):
    _ensure_category_exists(data_masuk["category_id"])
    produk = Product(**data_masuk)
    db.session.add(produk)
    _commit()
    return produk


def update_product(produk_id, data_masuk):
    produk = get_product(produk_id)
    if "category_id" in data_masuk:
        _ensure_category_exists(data_masuk["category_id"])
    for kunci, nilai in data_masuk.items():
        setattr(produk, kunci, nilai)
    _commit()
    return produk


def delete_product(produk_id):
    produk = get_product(produk_id)
    db.session.delete(produk)
    _commit()
