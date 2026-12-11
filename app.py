from flask import Flask, redirect, url_for, session

from config import APP_SECRET
from blueprints.auth import auth_bp
from blueprints.dashboard import dashboard_bp
from blueprints.users import users_bp
from blueprints.databases import databases_bp
from blueprints.access import access_bp
from blueprints.risks import risks_bp
from blueprints.logs import logs_bp


def create_app():
    app = Flask(__name__)
    app.secret_key = APP_SECRET

    app.register_blueprint(auth_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(users_bp)
    app.register_blueprint(databases_bp)
    app.register_blueprint(access_bp)
    app.register_blueprint(risks_bp)
    app.register_blueprint(logs_bp)

    @app.route("/")
    def index():
        if "admin_id" in session:
            return redirect(url_for("dashboard.home"))
        return redirect(url_for("auth.login"))

    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=True)
