from flask import Flask
from core.config import Config
from extensions.database import db, migrate
from models import modelo
from routes.__init__ import routes_app

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)
    migrate.init_app(app,db)

    routes_app(app)

    return app

app = create_app()

if __name__ == '__main__':
    app.run(port=5000, debug=True)