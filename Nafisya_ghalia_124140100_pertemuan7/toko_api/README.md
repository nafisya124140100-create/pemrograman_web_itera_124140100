# Toko API — REST API Category & Product

Backend REST API sederhana untuk mengelola **Kategori** dan **Produk** (relasi one-to-many),
dibangun dengan Flask, SQLAlchemy, Marshmallow, Alembic (Flask-Migrate), dan pytest.

## Fitur & Pemenuhan Ketentuan Tugas

| Ketentuan | Implementasi |
|---|---|
| ≥ 2 model berelasi | `Category` (1) ⟷ (N) `Product` lewat `products.category_id` (FK) + `db.relationship` dua arah (`back_populates`) |
| CRUD lengkap | Create, Read All (paginasi + filter), Read Detail, Update (PUT & PATCH), Delete untuk kedua entitas |
| Validasi Marshmallow | Input (`load`) & output (`dump`) divalidasi di `app/schemas/`; error → HTTP 400 berformat JSON |
| Service layer | Logika bisnis ada di `app/services/`, route hanya mengurus HTTP |
| Migrasi Alembic | `migrations/versions/3f2a9c1b7d10_...py` dijalankan dengan `flask db upgrade` |
| Unit test pytest | 26 test di `tests/` (endpoint kategori, endpoint produk, dan service layer) |

## Struktur Proyek

```
toko_api/
├── app/
│   ├── __init__.py          # application factory (create_app)
│   ├── config.py            # konfigurasi dev / testing / production
│   ├── extensions.py        # db & migrate (+ aktivasi FK SQLite)
│   ├── errors.py            # exception domain & error handler global
│   ├── models/              # Category, Product
│   ├── schemas/             # Marshmallow: validasi input/output
│   ├── services/            # logika bisnis
│   └── routes/              # blueprint (lapisan HTTP)
├── migrations/              # Alembic / Flask-Migrate
├── tests/                   # pytest
├── wsgi.py
└── requirements.txt
```

Alur request: `route` → `schema.load()` (validasi) → `service` (aturan bisnis + DB) → `schema.dump()` (serialisasi output).

## Menjalankan Aplikasi

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt

flask db upgrade                   # menerapkan migrasi -> membuat tabel (app.db)
flask run                          # http://127.0.0.1:5000
```

Konfigurasi opsional lewat environment variable:
`DATABASE_URL` (mis. `postgresql://user:pass@localhost/toko`) dan `APP_ENV` (`development` | `production`).

### Migrasi Database (Alembic)

```bash
flask db upgrade                   # terapkan semua migrasi
flask db downgrade                 # mundur satu revisi
flask db migrate -m "pesan"        # buat migrasi baru setelah mengubah model
flask db current                   # lihat revisi aktif
```

## Menjalankan Test

```bash
pytest -v
```

Test memakai SQLite in-memory sehingga tidak menyentuh database asli.

## Dokumentasi Endpoint

Base URL: `/api/v1`. Semua respons berformat JSON.

### Kategori

| Method | Endpoint | Keterangan | Status sukses |
|---|---|---|---|
| GET | `/categories?page=1&per_page=10` | Daftar kategori (paginasi) | 200 |
| GET | `/categories/<id>` | Detail kategori + daftar produknya | 200 |
| POST | `/categories` | Buat kategori | 201 |
| PUT | `/categories/<id>` | Ganti seluruh data (semua field wajib) | 200 |
| PATCH | `/categories/<id>` | Ubah sebagian field | 200 |
| DELETE | `/categories/<id>` | Hapus (ditolak 409 jika masih punya produk) | 204 |

Body: `name` (wajib, 1–100 karakter, unik tanpa memperhatikan huruf besar/kecil), `description` (opsional, maks 255).

### Produk

| Method | Endpoint | Keterangan | Status sukses |
|---|---|---|---|
| GET | `/products?page=&per_page=&category_id=&q=` | Daftar produk (paginasi, filter kategori, cari nama) | 200 |
| GET | `/products/<id>` | Detail produk (+ ringkasan kategori) | 200 |
| POST | `/products` | Buat produk | 201 |
| PUT | `/products/<id>` | Ganti seluruh data | 200 |
| PATCH | `/products/<id>` | Ubah sebagian field | 200 |
| DELETE | `/products/<id>` | Hapus produk | 204 |

Body: `name` (wajib, 1–150), `price` (wajib, > 0, 2 desimal), `stock` (opsional, integer ≥ 0, default 0), `category_id` (wajib, integer; kategori harus ada).

Endpoint tambahan: `GET /health`.

### Contoh Penggunaan

```bash
# Buat kategori
curl -X POST http://127.0.0.1:5000/api/v1/categories \
  -H "Content-Type: application/json" \
  -d '{"name": "Elektronik", "description": "Perangkat elektronik"}'

# Buat produk
curl -X POST http://127.0.0.1:5000/api/v1/products \
  -H "Content-Type: application/json" \
  -d '{"name": "Laptop", "price": "9500000", "stock": 5, "category_id": 1}'

# Ubah stok saja
curl -X PATCH http://127.0.0.1:5000/api/v1/products/1 \
  -H "Content-Type: application/json" -d '{"stock": 10}'
```

Respons sukses:

```json
{
  "data": {
    "id": 1, "name": "Laptop", "price": "9500000.00", "stock": 5,
    "category_id": 1, "created_at": "2026-12-10T09:00:00",
    "category": {"id": 1, "name": "Elektronik"}
  }
}
```

Respons daftar menyertakan `meta`: `{"page": 1, "per_page": 10, "total": 1, "pages": 1}`.

Respons error (format seragam):

```json
{
  "error": {
    "code": "validation_error",
    "message": "Data yang dikirim tidak valid.",
    "details": {"price": ["Must be greater than 0."]}
  }
}
```

| Status | Kode | Penyebab |
|---|---|---|
| 400 | `validation_error` / `bad_request` | Input gagal validasi / body bukan JSON object |
| 404 | `not_found` | Data tidak ditemukan |
| 409 | `conflict` | Nama kategori duplikat / kategori masih punya produk |
| 422 | `unprocessable_entity` | `category_id` pada produk tidak ada |

## Keputusan Desain

- **Relasi & integritas**: FK `ondelete="RESTRICT"` di database, plus pengecekan di service agar pesan error jelas.
- **Service layer** tidak bergantung pada `request`/`response`, sehingga mudah diuji langsung (`tests/test_services.py`).
- **`price` memakai `Numeric(12,2)`/`Decimal`**, bukan float, agar akurat untuk nilai uang; dikirim sebagai string di output.
- **Marshmallow** menolak field tak dikenal dan field read-only (`id`, `created_at`), serta men-strip spasi pada string.
