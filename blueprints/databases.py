from flask import Blueprint, render_template, request, redirect, url_for, flash

from db import fetch_all, fetch_one, execute
from helpers import admin_required, record_activity

databases_bp = Blueprint("databases", __name__)


@databases_bp.route("/databases")
@admin_required
def list_databases():
    rows = fetch_all("SELECT * FROM db_catalog ORDER BY db_id DESC")
    return render_template("databases.html", databases=rows)


@databases_bp.route("/databases/new", methods=["GET", "POST"])
@admin_required
def new_database():
    if request.method == "POST":
        database_name = request.form.get("database_name", "").strip()
        database_type = request.form.get("database_type", "").strip()
        host_address = request.form.get("host_address", "").strip()
        notes = request.form.get("notes", "").strip()

        if not database_name or not database_type:
            flash("Database name and type are required.", "danger")
            return render_template("add_database.html")

        execute(
            """INSERT INTO db_catalog (database_name, database_type, host_address, notes)
               VALUES (%s, %s, %s, %s)""",
            (database_name, database_type, host_address, notes),
        )
        record_activity("CREATE_DATABASE", f"Catalogued database '{database_name}'")
        flash("Database added to catalog.", "success")
        return redirect(url_for("databases.list_databases"))

    return render_template("add_database.html")


@databases_bp.route("/databases/<int:db_id>/remove")
@admin_required
def remove_database(db_id):
    target = fetch_one("SELECT * FROM db_catalog WHERE db_id=%s", (db_id,))
    execute("DELETE FROM db_catalog WHERE db_id = %s", (db_id,))
    if target:
        record_activity("REMOVE_DATABASE", f"Removed database '{target['database_name']}' (id={db_id})")
    flash("Database removed from catalog.", "info")
    return redirect(url_for("databases.list_databases"))
