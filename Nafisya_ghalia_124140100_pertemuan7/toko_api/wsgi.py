"""Entry point aplikasi. `flask run` dan `flask db ...` otomatis menemukan file ini."""
from app import create_app

app = create_app()

if __name__ == "__main__":
    app.run(debug=True)
