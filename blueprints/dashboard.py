from flask import Blueprint, render_template

from db import fetch_one, fetch_all
from helpers import admin_required

dashboard_bp = Blueprint("dashboard", __name__)


@dashboard_bp.route("/dashboard")
@admin_required
def home():
    summary = {
        "total_users": fetch_one("SELECT COUNT(*) c FROM app_users")["c"],
        "total_databases": fetch_one("SELECT COUNT(*) c FROM db_catalog")["c"],
        "pending": fetch_one(
            "SELECT COUNT(*) c FROM access_requests WHERE request_status='Pending'"
        )["c"],
        "active_grants": fetch_one(
            "SELECT COUNT(*) c FROM access_grants WHERE grant_status='Active'"
        )["c"],
        "open_risks": fetch_one(
            "SELECT COUNT(*) c FROM risk_register WHERE risk_status='Open'"
        )["c"],
    }
    latest_activity = fetch_all(
        "SELECT * FROM activity_log ORDER BY activity_time DESC LIMIT 8"
    )
    return render_template("dashboard.html", summary=summary, latest_activity=latest_activity)
