import sqlite3

from flask_migrate import Migrate
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import event
from sqlalchemy.engine import Engine

db = SQLAlchemy()
migrate = Migrate()


@event.listens_for(Engine, "connect")
def _enable_sqlite_foreign_keys(koneksi_db, _catatan):
    """SQLite secara default tidak menegakkan foreign key; aktifkan agar perilakunya
    sama dengan PostgreSQL/MySQL."""
    if isinstance(koneksi_db, sqlite3.Connection):
        kursor = koneksi_db.cursor()
        kursor.execute("PRAGMA foreign_keys=ON")
        kursor.close()
