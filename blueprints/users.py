from flask import Blueprint, render_template, request, redirect, url_for, flash

from db import fetch_all, fetch_one, execute
from helpers import admin_required, record_activity

users_bp = Blueprint("users", __name__)


@users_bp.route("/users")
@admin_required
def list_users():
    rows = fetch_all(
        """SELECT u.*, d.dept_title FROM app_users u
           LEFT JOIN departments d ON u.dept_id = d.dept_id
           ORDER BY u.user_id DESC"""
    )
    return render_template("users.html", users=rows)


@users_bp.route("/users/new", methods=["GET", "POST"])
@admin_required
def new_user():
    dept_list = fetch_all("SELECT * FROM departments ORDER BY dept_title")

    if request.method == "POST":
        full_name = request.form.get("full_name", "").strip()
        email_address = request.form.get("email_address", "").strip()
        dept_id = request.form.get("dept_id") or None

        if not full_name or not email_address:
            flash("Name and email are both required.", "danger")
            return render_template("add_user.html", departments=dept_list)

        execute(
            "INSERT INTO app_users (full_name, email_address, dept_id) VALUES (%s, %s, %s)",
            (full_name, email_address, dept_id),
        )
        record_activity("CREATE_USER", f"Registered user '{full_name}' ({email_address})")
        flash("User registered.", "success")
        return redirect(url_for("users.list_users"))

    return render_template("add_user.html", departments=dept_list)


@users_bp.route("/users/<int:user_id>/remove")
@admin_required
def remove_user(user_id):
    target = fetch_one("SELECT * FROM app_users WHERE user_id=%s", (user_id,))
    execute("DELETE FROM app_users WHERE user_id = %s", (user_id,))
    if target:
        record_activity("REMOVE_USER", f"Removed user '{target['full_name']}' (id={user_id})")
    flash("User removed.", "info")
    return redirect(url_for("users.list_users"))
