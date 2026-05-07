from flask import render_template, redirect, url_for, request, flash, jsonify
from .. import db
from ..models.user import User
from ..adminlog import admin_required
from . import admin_bp


@admin_bp.route("/dashboard/")
@admin_required
def dashboard():
    page = request.args.get('page', 1, type=int)
    users = User.query.paginate(page=page, per_page=10)
    return render_template("admin/dashboard.html", users=users)


@admin_bp.route("/users/", methods=["GET"])
@admin_required
def list_users():
    users = User.query.all()
    return jsonify([{
        "id": user.id,
        "username": user.username,
        "email": user.email,
        "role": user.role
    } for user in users])


@admin_bp.route("/users/<int:user_id>/", methods=["GET"])
@admin_required
def view_user(user_id):
    user = User.query.get_or_404(user_id)
    return render_template("admin/view_user.html", user=user)


@admin_bp.route("/users/<int:user_id>/edit/", methods=["GET", "POST"])
@admin_required
def edit_user(user_id):
    user = User.query.get_or_404(user_id)

    if request.method == "POST":
        try:
            username = request.form.get("username", "").strip()
            email = request.form.get("email", "").strip()
            role = request.form.get("role", "user")

            if not username or not email:
                flash("Username and email are required.", "error")
                return render_template("admin/edit_user.html", user=user), 400

            existing_user = User.query.filter_by(email=email).first()
            if existing_user and existing_user.id != user_id:
                flash("Email already taken.", "error")
                return render_template("admin/edit_user.html", user=user), 409

            user.username = username
            user.email = email
            user.role = role

            db.session.commit()
            flash(f"User {username} updated successfully.", "success")
            return redirect(url_for("admin.dashboard"))

        except Exception as e:
            db.session.rollback()
            flash(f"Error updating user: {str(e)}", "error")
            return render_template("admin/edit_user.html", user=user), 500

    return render_template("admin/edit_user.html", user=user)


@admin_bp.route("/users/<int:user_id>/delete/", methods=["POST"])
@admin_required
def delete_user(user_id):
    user = User.query.get_or_404(user_id)

    try:
        db.session.delete(user)
        db.session.commit()
        flash(f"User {user.username} deleted successfully.", "success")
    except Exception as e:
        db.session.rollback()
        flash(f"Error deleting user: {str(e)}", "error")

    return redirect(url_for("admin.dashboard"))
