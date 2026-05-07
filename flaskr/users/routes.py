from flask import render_template, redirect, url_for, request, flash
from werkzeug.security import check_password_hash, generate_password_hash
from .. import db
from ..models.user import User
from ..adminlog import login_required
from . import users_bp


@users_bp.route("/profile/")
@login_required
def profile():
    return render_template("users/profile.html", user=request.current_user)


@users_bp.route("/profile/edit/", methods=["GET", "POST"])
@login_required
def edit_profile():
    user = request.current_user

    if request.method == "POST":
        try:
            username = request.form.get("username", "").strip()
            email = request.form.get("email", "").strip()
            current_password = request.form.get("current_password", "")
            new_password = request.form.get("new_password", "").strip()
            confirm_password = request.form.get("confirm_password", "").strip()

            if not username or not email:
                flash("Username and email are required.", "error")
                return render_template("users/edit_profile.html", user=user), 400

            user.username = username
            user.email = email

            if new_password:
                if not current_password:
                    flash("Current password required to change password.", "error")
                    return render_template("users/edit_profile.html", user=user), 400

                if not check_password_hash(user.password, current_password):
                    flash("Current password is incorrect.", "error")
                    return render_template("users/edit_profile.html", user=user), 401

                if new_password != confirm_password:
                    flash("New passwords do not match.", "error")
                    return render_template("users/edit_profile.html", user=user), 400

                if len(new_password) < 6:
                    flash("Password must be at least 6 characters.", "error")
                    return render_template("users/edit_profile.html", user=user), 400

                user.password = generate_password_hash(new_password)

            db.session.commit()
            flash("Profile updated successfully.", "success")
            return redirect(url_for("users.profile"))

        except Exception as e:
            db.session.rollback()
            flash(f"Error updating profile: {str(e)}", "error")
            return render_template("users/edit_profile.html", user=user), 500

    return render_template("users/edit_profile.html", user=user)
