from flask import Blueprint, jsonify, request

from ..schemas import CategoryDetailSchema, CategorySchema, PaginationSchema
from ..services import category_service
from .helpers import get_json_body, paginated_response

bp = Blueprint("categories", __name__, url_prefix="/api/v1/categories")

skema_kategori = CategorySchema()
skema_detail_kategori = CategoryDetailSchema()


@bp.get("")
def list_categories():
    parameter = PaginationSchema().load(request.args.to_dict())
    hasil_halaman = category_service.list_categories(**parameter)
    return paginated_response(hasil_halaman, skema_kategori)


@bp.get("/<int:kategori_id>")
def get_category(kategori_id):
    kategori = category_service.get_category(kategori_id)
    return jsonify({"data": skema_detail_kategori.dump(kategori)})


@bp.post("")
def create_category():
    data_masuk = skema_kategori.load(get_json_body())
    kategori = category_service.create_category(data_masuk)
    return jsonify({"data": skema_kategori.dump(kategori)}), 201


@bp.route("/<int:kategori_id>", methods=["PUT", "PATCH"])
def update_category(kategori_id):
    sebagian = request.method == "PATCH"
    data_masuk = skema_kategori.load(get_json_body(), partial=sebagian)
    kategori = category_service.update_category(kategori_id, data_masuk)
    return jsonify({"data": skema_kategori.dump(kategori)})


@bp.delete("/<int:kategori_id>")
def delete_category(kategori_id):
    category_service.delete_category(kategori_id)
    return "", 204
