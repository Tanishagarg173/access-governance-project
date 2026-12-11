from flask import Blueprint, render_template

from db import fetch_all
from helpers import admin_required

logs_bp = Blueprint("logs", __name__)


@logs_bp.route("/activity-log")
@admin_required
def view_log():
    rows = fetch_all("SELECT * FROM activity_log ORDER BY activity_time DESC")
    return render_template("audit_logs.html", logs=rows)
