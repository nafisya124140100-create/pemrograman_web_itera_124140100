from flask import Blueprint, jsonify, request

from ..schemas import ProductFilterSchema, ProductSchema
from ..services import product_service
from .helpers import get_json_body, paginated_response

bp = Blueprint("products", __name__, url_prefix="/api/v1/products")

skema_produk = ProductSchema()


@bp.get("")
def list_products():
    parameter = ProductFilterSchema().load(request.args.to_dict())
    hasil_halaman = product_service.list_products(**parameter)
    return paginated_response(hasil_halaman, skema_produk)


@bp.get("/<int:produk_id>")
def get_product(produk_id):
    produk = product_service.get_product(produk_id)
    return jsonify({"data": skema_produk.dump(produk)})


@bp.post("")
def create_product():
    data_masuk = skema_produk.load(get_json_body())
    produk = product_service.create_product(data_masuk)
    return jsonify({"data": skema_produk.dump(produk)}), 201


@bp.route("/<int:produk_id>", methods=["PUT", "PATCH"])
def update_product(produk_id):
    sebagian = request.method == "PATCH"
    data_masuk = skema_produk.load(get_json_body(), partial=sebagian)
    produk = product_service.update_product(produk_id, data_masuk)
    return jsonify({"data": skema_produk.dump(produk)})


@bp.delete("/<int:produk_id>")
def delete_product(produk_id):
    product_service.delete_product(produk_id)
    return "", 204
