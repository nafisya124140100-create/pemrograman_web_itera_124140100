from marshmallow import Schema, fields, validate

from .common import StripStringsMixin


class CategorySchema(StripStringsMixin, Schema):
    id = fields.Int(dump_only=True)
    name = fields.Str(required=True, validate=validate.Length(min=1, max=100))
    description = fields.Str(allow_none=True, validate=validate.Length(max=255))
    created_at = fields.DateTime(dump_only=True)


class CategoryDetailSchema(CategorySchema):
    """Detail kategori + daftar produk di dalamnya (hanya untuk output)."""

    products = fields.Nested(
        "ProductSchema",
        many=True,
        only=("id", "name", "price", "stock"),
        dump_only=True,
    )
