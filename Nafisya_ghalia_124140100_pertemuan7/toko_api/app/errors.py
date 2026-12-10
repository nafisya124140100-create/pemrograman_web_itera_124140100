"""Exception domain + handler global agar semua error berformat JSON seragam."""
from flask import jsonify
from marshmallow import ValidationError
from werkzeug.exceptions import HTTPException

from .extensions import db


class AppError(Exception):
    status_code = 400
    code = "bad_request"

    def __init__(self, pesan, rincian=None):
        super().__init__(pesan)
        self.pesan = pesan
        self.rincian = rincian


class NotFoundError(AppError):
    status_code = 404
    code = "not_found"


class ConflictError(AppError):
    status_code = 409
    code = "conflict"


class BusinessRuleError(AppError):
    status_code = 422
    code = "unprocessable_entity"


def _error_response(status_http, kode, pesan, rincian=None):
    isi = {"error": {"code": kode, "message": pesan}}
    if rincian is not None:
        isi["error"]["details"] = rincian
    return jsonify(isi), status_http


def register_error_handlers(aplikasi):
    @aplikasi.errorhandler(AppError)
    def handle_app_error(kesalahan):
        return _error_response(
            kesalahan.status_code, kesalahan.code, kesalahan.pesan, kesalahan.rincian
        )

    @aplikasi.errorhandler(ValidationError)
    def handle_validation_error(kesalahan):
        return _error_response(
            400, "validation_error", "Data yang dikirim tidak valid.", kesalahan.messages
        )

    @aplikasi.errorhandler(HTTPException)
    def handle_http_exception(kesalahan):
        return _error_response(
            kesalahan.code,
            kesalahan.name.lower().replace(" ", "_"),
            kesalahan.description,
        )

    @aplikasi.errorhandler(Exception)
    def handle_unexpected(kesalahan):
        db.session.rollback()
        aplikasi.logger.exception("Unhandled error: %s", kesalahan)
        return _error_response(500, "internal_error", "Terjadi kesalahan pada server.")
