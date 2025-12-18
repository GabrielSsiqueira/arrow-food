from .auth import bp
from .categoria import categoria_bp
from .main import publico_bp
from .prato import prato_bp
from .admin import admin_bp


def routes_app(app):
    app.register_blueprint(publico_bp)
    app.register_blueprint(bp)
    app.register_blueprint(categoria_bp)
    app.register_blueprint(prato_bp)
    app.register_blueprint(admin_bp)
