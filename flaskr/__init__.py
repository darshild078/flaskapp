import os
from flask import Flask
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

def create_app():
    app = Flask(__name__, instance_relative_config=True)

    app.config.from_mapping(
        SECRET_KEY=os.environ.get("SECRET_KEY", "dev-secret-key-change-in-production"),
        SQLALCHEMY_DATABASE_URI=f"sqlite:///{os.path.join(app.instance_path, 'flaskr.sqlite')}",
    )

    os.makedirs(app.instance_path, exist_ok=True)

    db.init_app(app)

    from .auth import auth_bp
    from .main import main_bp
    from .admin import admin_bp
    from .users import users_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(main_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(users_bp)

    with app.app_context():
        from . import models
        db.create_all()
        _seed_admin(app)

    return app


def _seed_admin(app):
    from .models.user import User
    from werkzeug.security import generate_password_hash

    if not User.query.filter_by(role="admin").first():
        existing = User.query.filter_by(username="admin").first()
        if existing:
            existing.role = "admin"
        else:
            admin = User(
                username="admin",
                email="admin@admin.com",
                password=generate_password_hash("Admin@123"),
                role="admin",
            )
            db.session.add(admin)
        db.session.commit()
