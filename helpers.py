from functools import wraps
from flask import session, redirect, url_for, flash
from db import execute


def record_activity(activity, activity_details=""):
    # saves every admin action in activity_log
    performed_by = session.get("admin_user", "system")
    execute(
        "INSERT INTO activity_log (activity, performed_by, activity_details) "
        "VALUES (%s, %s, %s)",
        (activity, performed_by, activity_details),
    )


def admin_required(view_func):
    # only logged in admin can open the page
    @wraps(view_func)
    def wrapped(*args, **kwargs):
        if "admin_id" not in session:
            flash("Please sign in first.", "warning")
            return redirect(url_for("auth.login"))
        return view_func(*args, **kwargs)
    return wrapped
