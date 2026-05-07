from flask import flash, redirect, render_template, request, url_for, current_app
from pydantic import ValidationError
from werkzeug.security import check_password_hash, generate_password_hash
import jwt as _jwt
from . import auth_bp
from .. import db
from ..models.user import User
from ..schemas.user_schema import UserLoginSchema, UserRegisterSchema
from datetime import datetime, timezone, timedelta


@auth_bp.route("/register/", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        try:
            data = UserRegisterSchema(
                username=request.form.get("username", ""),
                email=request.form.get("email", ""),
                password=request.form.get("password", ""),
            )
        except ValidationError as e:
            flash(e.errors()[0]["msg"])
            return render_template("auth/register.html"), 400

        if User.query.filter_by(email=data.email).first():
            flash("Email already exists.")
            return render_template("auth/register.html"), 409

        user = User(username=data.username, email=data.email, password=generate_password_hash(data.password))
        db.session.add(user)
        db.session.commit()

        flash("Registration successful. Please log in.")
        return redirect(url_for("auth.login"))

    return render_template("auth/register.html")


@auth_bp.route("/login/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        try:
            data = UserLoginSchema(
                email=request.form.get("email", ""),
                password=request.form.get("password", ""),
            )
        except ValidationError as e:
            flash(e.errors()[0]["msg"])
            return render_template("auth/login.html"), 400

        user = User.query.filter_by(email=data.email).first()

        if user is None or not check_password_hash(user.password, data.password):
            flash("Invalid email or password.")
            return render_template("auth/login.html"), 401

        token = _jwt.encode(
            {
                "id": user.id,
                "email": user.email,
                "role": user.role,
                "exp": datetime.now(timezone.utc) + timedelta(hours=1)
            },
            current_app.config['SECRET_KEY'],
            algorithm="HS256"
        )

        if user.role == "admin":
            resp = redirect(url_for("admin.dashboard"))
        else:
            resp = redirect(url_for("main.dashboard"))

        resp.set_cookie("access_token", token, httponly=True, secure=False, samesite="Lax")
        return resp

    return render_template("auth/login.html")


@auth_bp.route("/logout/")
def logout():
    resp = redirect(url_for("auth.login"))
    resp.set_cookie("access_token", "", expires=0)
    flash("You have been logged out.")
    return resp
