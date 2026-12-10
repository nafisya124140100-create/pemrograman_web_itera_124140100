"""Logika bisnis untuk Category. Tidak mengenal request/response Flask."""
from sqlalchemy import func
from sqlalchemy.exc import IntegrityError

from ..errors import ConflictError, NotFoundError
from ..extensions import db
from ..models import Category, Product


def list_categories(page=1, per_page=10):
    pernyataan = db.select(Category).order_by(Category.id)
    return db.paginate(pernyataan, page=page, per_page=per_page, error_out=False)


def get_category(kategori_id):
    kategori = db.session.get(Category, kategori_id)
    if kategori is None:
        raise NotFoundError(f"Kategori dengan id {kategori_id} tidak ditemukan.")
    return kategori


def _ensure_unique_name(nama, kecuali_id=None):
    pernyataan = db.select(Category.id).where(func.lower(Category.name) == nama.lower())
    if kecuali_id is not None:
        pernyataan = pernyataan.where(Category.id != kecuali_id)
    if db.session.scalar(pernyataan) is not None:
        raise ConflictError(f"Kategori dengan nama '{nama}' sudah ada.")


def _commit():
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        raise ConflictError("Data melanggar batasan integritas database.")


def create_category(data_masuk):
    _ensure_unique_name(data_masuk["name"])
    kategori = Category(**data_masuk)
    db.session.add(kategori)
    _commit()
    return kategori


def update_category(kategori_id, data_masuk):
    kategori = get_category(kategori_id)
    if "name" in data_masuk:
        _ensure_unique_name(data_masuk["name"], kecuali_id=kategori_id)
    for kunci, nilai in data_masuk.items():
        setattr(kategori, kunci, nilai)
    _commit()
    return kategori


def delete_category(kategori_id):
    kategori = get_category(kategori_id)
    jumlah_produk = db.session.scalar(
        db.select(func.count(Product.id)).where(Product.category_id == kategori_id)
    )
    if jumlah_produk:
        raise ConflictError(
            f"Kategori masih memiliki {jumlah_produk} produk. "
            "Pindahkan atau hapus produk terlebih dahulu."
        )
    db.session.delete(kategori)
    _commit()
