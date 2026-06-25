"""
Fabrique d'application (application factory).

create_app() assemble l'application : base de donnees, API REST, et les deux
pages web (tableau de bord et formulaire de soumission).
"""

from pathlib import Path

from flask import Flask, render_template

from .database import db
from .api import api


def create_app(config: dict | None = None) -> Flask:
    app = Flask(__name__, static_folder="../static", template_folder="../templates")

    chemin_base = Path(app.root_path).parent / "flowdesk.db"
    app.config["SQLALCHEMY_DATABASE_URI"] = f"sqlite:///{chemin_base}"
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    if config:
        app.config.update(config)

    db.init_app(app)
    with app.app_context():
        from . import models  # enregistre les tables
        db.create_all()

    app.register_blueprint(api, url_prefix="/api")

    @app.route("/")
    def dashboard():
        return render_template("dashboard.html")

    @app.route("/soumettre")
    def soumettre():
        return render_template("soumettre.html")

    return app
