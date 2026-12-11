from flask import Blueprint, render_template, request, redirect, url_for, flash

from db import fetch_all, execute
from helpers import admin_required, record_activity

risks_bp = Blueprint("risks", __name__)


@risks_bp.route("/risks")
@admin_required
def list_risks():
    rows = fetch_all(
        """SELECT r.*, u.full_name, c.database_name
           FROM risk_register r
           LEFT JOIN app_users u ON r.user_id = u.user_id
           LEFT JOIN db_catalog c ON r.db_id = c.db_id
           ORDER BY r.logged_on DESC"""
    )
    return render_template("security_risks.html", risks=rows)


@risks_bp.route("/risks/new", methods=["GET", "POST"])
@admin_required
def new_risk():
    user_options = fetch_all("SELECT * FROM app_users ORDER BY full_name")
    db_options = fetch_all("SELECT * FROM db_catalog ORDER BY database_name")

    if request.method == "POST":
        risk_title = request.form.get("risk_title", "").strip()
        risk_desc = request.form.get("risk_desc", "").strip()
        severity_level = request.form.get("severity_level", "Low")
        user_id = request.form.get("user_id") or None
        db_id = request.form.get("db_id") or None

        if not risk_title:
            flash("A risk title is required.", "danger")
            return render_template("add_risk.html", users=user_options, databases=db_options)

        execute(
            """INSERT INTO risk_register (risk_title, risk_desc, severity_level, user_id, db_id)
               VALUES (%s, %s, %s, %s, %s)""",
            (risk_title, risk_desc, severity_level, user_id, db_id),
        )
        record_activity("LOG_RISK", f"Logged risk '{risk_title}' ({severity_level})")
        flash("Security risk logged.", "success")
        return redirect(url_for("risks.list_risks"))

    return render_template("add_risk.html", users=user_options, databases=db_options)


@risks_bp.route("/risks/<int:risk_id>/resolve")
@admin_required
def resolve_risk(risk_id):
    execute("UPDATE risk_register SET risk_status='Resolved' WHERE risk_id=%s", (risk_id,))
    record_activity("RESOLVE_RISK", f"Resolved risk_id={risk_id}")
    flash("Risk marked resolved.", "success")
    return redirect(url_for("risks.list_risks"))
