from . import categories, products


def register_blueprints(aplikasi):
    aplikasi.register_blueprint(categories.bp)
    aplikasi.register_blueprint(products.bp)
