from marshmallow import EXCLUDE, Schema, fields, pre_load, validate


class StripStringsMixin:
    """Buang spasi di awal/akhir semua nilai string sebelum divalidasi."""

    @pre_load
    def strip_strings(self, data_masuk, **opsi_tambahan):
        if isinstance(data_masuk, dict):
            return {
                kunci: nilai.strip() if isinstance(nilai, str) else nilai
                for kunci, nilai in data_masuk.items()
            }
        return data_masuk


class PaginationSchema(Schema):
    """Validasi query string ?page=&per_page= (parameter tak dikenal diabaikan)."""

    class Meta:
        unknown = EXCLUDE

    page = fields.Int(load_default=1, validate=validate.Range(min=1))
    per_page = fields.Int(load_default=10, validate=validate.Range(min=1, max=100))
