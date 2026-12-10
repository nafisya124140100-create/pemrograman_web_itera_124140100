from flask import jsonify, request

from ..errors import AppError


def get_json_body():
    """Ambil body JSON; tolak jika bukan object JSON."""
    data_masuk = request.get_json(silent=True)
    if not isinstance(data_masuk, dict):
        raise AppError("Body request harus berupa JSON object.")
    return data_masuk


def paginated_response(hasil_halaman, skema):
    return jsonify(
        {
            "data": skema.dump(hasil_halaman.items, many=True),
            "meta": {
                "page": hasil_halaman.page,
                "per_page": hasil_halaman.per_page,
                "total": hasil_halaman.total,
                "pages": hasil_halaman.pages,
            },
        }
    )
