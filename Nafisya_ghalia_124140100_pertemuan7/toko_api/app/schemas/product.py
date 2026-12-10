from decimal import Decimal

from marshmallow import Schema, fields, validate

from .category import CategorySchema
from .common import PaginationSchema, StripStringsMixin


class ProductSchema(StripStringsMixin, Schema):
    id = fields.Int(dump_only=True)
    name = fields.Str(required=True, validate=validate.Length(min=1, max=150))
    price = fields.Decimal(
        required=True,
        places=2,
        as_string=True,
        validate=validate.Range(
            min=Decimal("0"), max=Decimal("9999999999.99"), min_inclusive=False
        ),
    )
    stock = fields.Int(load_default=0, strict=True, validate=validate.Range(min=0))
    category_id = fields.Int(required=True, strict=True)
    created_at = fields.DateTime(dump_only=True)
    category = fields.Nested(CategorySchema, only=("id", "name"), dump_only=True)


class ProductFilterSchema(PaginationSchema):
    category_id = fields.Int()
    q = fields.Str(validate=validate.Length(min=1, max=100))
