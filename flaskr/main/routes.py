from flask import redirect, render_template, url_for, request
from . import main_bp
from ..adminlog import login_required


@main_bp.route("/")
def index():
    return redirect(url_for("main.dashboard"))


@main_bp.route("/dashboard/")
@login_required
def dashboard():
    user = request.current_user
    if user.role == "admin":
        return redirect(url_for("admin.dashboard"))
    return render_template("dashboard.html", user=user)
