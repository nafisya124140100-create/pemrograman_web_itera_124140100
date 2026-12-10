import os

from flask import Flask, jsonify

from .config import konfigurasi_berdasarkan_nama
from .errors import register_error_handlers
from .extensions import db, migrate


def create_app(nama_konfigurasi=None):
    """Application factory."""
    nama_konfigurasi = nama_konfigurasi or os.getenv("APP_ENV", "development")

    aplikasi = Flask(__name__)
    aplikasi.config.from_object(konfigurasi_berdasarkan_nama[nama_konfigurasi])

    db.init_app(aplikasi)
    migrate.init_app(aplikasi, db)

    from . import models
    from .routes import register_blueprints

    register_blueprints(aplikasi)
    register_error_handlers(aplikasi)

    @aplikasi.get("/health")
    def health():
        return jsonify({"status": "ok"})

    return aplikasi
