from datetime import date
from flask import Blueprint, render_template, request, redirect, url_for, flash

from db import fetch_all, fetch_one, execute
from helpers import admin_required, record_activity

access_bp = Blueprint("access", __name__)


# Access requests
@access_bp.route("/requests")
@admin_required
def list_requests():
    rows = fetch_all(
        """SELECT r.*, u.full_name, c.database_name
           FROM access_requests r
           JOIN app_users u ON r.user_id = u.user_id
           JOIN db_catalog c ON r.db_id = c.db_id
           ORDER BY r.requested_on DESC"""
    )
    return render_template("access_requests.html", requests=rows)


@access_bp.route("/requests/new", methods=["GET", "POST"])
@admin_required
def new_request():
    user_options = fetch_all("SELECT * FROM app_users ORDER BY full_name")
    db_options = fetch_all("SELECT * FROM db_catalog ORDER BY database_name")

    if request.method == "POST":
        user_id = request.form.get("user_id")
        db_id = request.form.get("db_id")
        access_level = request.form.get("access_level")
        purpose = request.form.get("purpose", "").strip()

        if not user_id or not db_id or not access_level:
            flash("User, database and access level are required.", "danger")
            return render_template("add_request.html", users=user_options, databases=db_options)

        execute(
            """INSERT INTO access_requests (user_id, db_id, access_level, purpose)
               VALUES (%s, %s, %s, %s)""",
            (user_id, db_id, access_level, purpose),
        )
        record_activity("CREATE_REQUEST", f"New request: user_id={user_id}, db_id={db_id}")
        flash("Access request submitted.", "success")
        return redirect(url_for("access.list_requests"))

    return render_template("add_request.html", users=user_options, databases=db_options)


@access_bp.route("/requests/<int:req_id>/approve", methods=["POST"])
@admin_required
def approve(req_id):
    req = fetch_one("SELECT * FROM access_requests WHERE req_id=%s", (req_id,))
    if not req or req["request_status"] != "Pending":
        flash("That request cannot be approved.", "danger")
        return redirect(url_for("access.list_requests"))

    duration_type = request.form.get("duration_type", "Permanent")
    expires_on = request.form.get("expires_on") or None
    if duration_type == "Permanent":
        expires_on = None

    execute("UPDATE access_requests SET request_status='Approved' WHERE req_id=%s", (req_id,))
    execute(
        """INSERT INTO access_grants
           (req_id, user_id, db_id, access_level, duration_type, granted_on, expires_on, grant_status)
           VALUES (%s, %s, %s, %s, %s, %s, %s, 'Active')""",
        (
            req_id,
            req["user_id"],
            req["db_id"],
            req["access_level"],
            duration_type,
            date.today(),
            expires_on,
        ),
    )
    record_activity("APPROVE_REQUEST", f"Approved req_id={req_id} as {duration_type}")
    flash("Request approved; access granted.", "success")
    return redirect(url_for("access.list_requests"))


@access_bp.route("/requests/<int:req_id>/reject", methods=["POST"])
@admin_required
def reject(req_id):
    execute("UPDATE access_requests SET request_status='Rejected' WHERE req_id=%s", (req_id,))
    record_activity("REJECT_REQUEST", f"Rejected req_id={req_id}")
    flash("Request rejected.", "info")
    return redirect(url_for("access.list_requests"))


# Access grants
@access_bp.route("/grants")
@admin_required
def list_grants():
    rows = fetch_all(
        """SELECT g.*, u.full_name, c.database_name
           FROM access_grants g
           JOIN app_users u ON g.user_id = u.user_id
           JOIN db_catalog c ON g.db_id = c.db_id
           ORDER BY g.grant_id DESC"""
    )
    return render_template("access_grants.html", grants=rows)


@access_bp.route("/grants/<int:grant_id>/revoke")
@admin_required
def revoke(grant_id):
    execute("UPDATE access_grants SET grant_status='Revoked' WHERE grant_id=%s", (grant_id,))
    record_activity("REVOKE_GRANT", f"Revoked grant_id={grant_id}")
    flash("Grant revoked.", "info")
    return redirect(url_for("access.list_grants"))


@access_bp.route("/grants/check-expiry")
@admin_required
def check_expiry():
    # admin clicks a button to check, not automatic
    overdue = fetch_all(
        """SELECT * FROM access_grants
           WHERE duration_type='Temporary' AND grant_status='Active'
             AND expires_on IS NOT NULL AND expires_on < %s""",
        (date.today(),),
    )
    for grant in overdue:
        execute("UPDATE access_grants SET grant_status='Expired' WHERE grant_id=%s", (grant["grant_id"],))

    record_activity("CHECK_EXPIRY", f"{len(overdue)} temporary grant(s) expired")
    flash(f"Checked expiry: {len(overdue)} grant(s) marked Expired.", "info")
    return redirect(url_for("access.list_grants"))
