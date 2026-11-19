
from flask import Flask
from flask_jwt_extended import JWTManager


def create_app(config_name):
    app = Flask(__name__)

    from .config import config_by_name
    app.config.from_object(config_by_name[config_name])

    from .extensions import db, migrate
    db.init_app(app)
    migrate.init_app(app, db)

    # Initialize JWT authentication
    JWTManager(app)

    # Register database models
    from . import models

    # Register blueprints
    from .main import main_bp
    app.register_blueprint(main_bp)

    from .auth import auth_bp
    app.register_blueprint(auth_bp)
    
    from .meals import meals_bp
    app.register_blueprint(meals_bp)

    return app
