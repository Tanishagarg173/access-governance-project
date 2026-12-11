import hashlib
from flask import Blueprint, render_template, request, redirect, url_for, session, flash

from db import fetch_one
from helpers import record_activity

auth_bp = Blueprint("auth", __name__)


def hash_password(raw_password: str) -> str:
    return hashlib.sha256(raw_password.encode("utf-8")).hexdigest()


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("admin_user", "").strip()
        password = request.form.get("admin_pass", "")

        admin = fetch_one(
            "SELECT * FROM admins WHERE admin_user = %s", (username,)
        )

        if admin and admin["admin_pass"] == hash_password(password):
            session["admin_id"] = admin["admin_id"]
            session["admin_user"] = admin["admin_user"]
            record_activity("LOGIN", f"'{username}' signed in")
            flash("Signed in successfully.", "success")
            return redirect(url_for("dashboard.home"))

        flash("Incorrect username or password.", "danger")

    return render_template("login.html")


@auth_bp.route("/logout")
def logout():
    if "admin_user" in session:
        record_activity("LOGOUT", f"'{session['admin_user']}' signed out")
    session.clear()
    flash("Signed out.", "info")
    return redirect(url_for("auth.login"))
