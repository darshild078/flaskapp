from functools import wraps
from flask import redirect, url_for, request, current_app
import jwt as _jwt
from .models.user import User


def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        token = request.cookies.get("access_token")
        if not token:
            return redirect(url_for("auth.login"))

        try:
            payload = _jwt.decode(token, current_app.config['SECRET_KEY'], algorithms=["HS256"])
            user_id = payload.get("id")
        except (_jwt.ExpiredSignatureError, _jwt.InvalidTokenError):
            return redirect(url_for("auth.login"))

        user = User.query.filter_by(id=user_id).first()
        if user is None:
            return redirect(url_for("auth.login"))

        request.current_user = user
        return f(*args, **kwargs)

    return decorated_function


def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        token = request.cookies.get("access_token")
        if not token:
            return redirect(url_for("auth.login"))

        try:
            payload = _jwt.decode(token, current_app.config['SECRET_KEY'], algorithms=["HS256"])
            user_id = payload.get("id")
        except (_jwt.ExpiredSignatureError, _jwt.InvalidTokenError):
            return redirect(url_for("auth.login"))

        user = User.query.filter_by(id=user_id).first()
        if user is None or user.role != "admin":
            return redirect(url_for("main.dashboard"))

        request.current_user = user
        return f(*args, **kwargs)

    return decorated_function
