
from flask import Blueprint, request, jsonify, g
from flask_jwt_extended import create_access_token
from werkzeug.security import generate_password_hash, check_password_hash
from sqlalchemy.exc import IntegrityError

from .extensions import db
from .models import User
from .auth_decorators import require_auth


auth_bp = Blueprint("auth", __name__)


# --------------------------------
# HELPER: STANDARD ERROR RESPONSE
# --------------------------------
def validation_error(fields):
    return jsonify({
        "error": {
            "type": "validation_error",
            "message": "There were problems with your input",
            "fields": fields
        }
    }), 400


# --------------------------------
# REGISTER A NEW USER
# --------------------------------
@auth_bp.route("/register", methods=["POST"])
def register():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return validation_error({
            "body": "A valid JSON object is required"
        })

    username = data.get("username")
    email = data.get("email")
    password = data.get("password")

    errors = {}

    # Validate username
    if not isinstance(username, str):
        errors["username"] = "Username is required"
    else:
        username = username.strip()

        if len(username) < 3 or len(username) > 80:
            errors["username"] = (
                "Username must be between 3 and 80 characters"
            )

    # Validate email
    if not isinstance(email, str):
        errors["email"] = "Email is required"
    else:
        email = email.strip()

        if (
            not email
            or len(email) > 255
            or email.count("@") != 1
            or "." not in email.split("@")[-1]
        ):
            errors["email"] = "A valid email address is required"

    # Validate password
    if not isinstance(password, str) or len(password) < 8:
        errors["password"] = (
            "Password must be at least 8 characters"
        )

    if errors:
        return validation_error(errors)

    # Check for duplicate username
    if User.query.filter_by(username=username).first():
        return jsonify({
            "error": {
                "type": "conflict_error",
                "message": "Username is already taken"
            }
        }), 409

    # Check for duplicate email
    if User.query.filter_by(email=email).first():
        return jsonify({
            "error": {
                "type": "conflict_error",
                "message": "Email is already in use"
            }
        }), 409

    user = User(
        username=username,
        email=email,
        password_hash=generate_password_hash(password)
    )

    db.session.add(user)

    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify({
            "error": {
                "type": "conflict_error",
                "message": "Username or email is already in use"
            }
        }), 409

    return jsonify({
        "user": {
            "id": user.id,
            "username": user.username,
            "email": user.email
        }
    }), 201


# --------------------------------
# LOGIN
# --------------------------------
@auth_bp.route("/login", methods=["POST"])
def login():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return validation_error({
            "body": "A valid JSON object is required"
        })

    identifier = data.get("identifier")
    password = data.get("password")

    if (
        not isinstance(identifier, str)
        or not identifier.strip()
        or not isinstance(password, str)
    ):
        return jsonify({
            "error": {
                "type": "auth_error",
                "message": "Invalid username/email or password"
            }
        }), 401

    identifier = identifier.strip()

    user = User.query.filter(
        (User.username == identifier) |
        (User.email == identifier)
    ).first()

    if user is None or not check_password_hash(
        user.password_hash, password
    ):
        return jsonify({
            "error": {
                "type": "auth_error",
                "message": "Invalid username/email or password"
            }
        }), 401

    access_token = create_access_token(
        identity=str(user.id),
        additional_claims={"role": user.role}
    )

    return jsonify({
        "token": access_token,
        "user": {
            "id": user.id,
            "username": user.username,
            "email": user.email
        }
    }), 200


# --------------------------------
# GET CURRENT USER PROFILE
# --------------------------------
@auth_bp.route("/me", methods=["GET"])
@require_auth
def get_me():
    user = db.session.get(User, g.user_id)

    if user is None:
        return jsonify({
            "error": {
                "type": "auth_error",
                "message": "Invalid token"
            }
        }), 401

    return jsonify({
        "user": {
            "id": user.id,
            "username": user.username,
            "email": user.email
        }
    }), 200


# --------------------------------
# UPDATE CURRENT USER PROFILE
# --------------------------------
@auth_bp.route("/me", methods=["PATCH"])
@require_auth
def update_me():
    user = db.session.get(User, g.user_id)

    if user is None:
        return jsonify({
            "error": {
                "type": "auth_error",
                "message": "Invalid token"
            }
        }), 401

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return validation_error({
            "body": "A valid JSON object is required"
        })

    allowed_fields = {"username", "email"}

    errors = {}

    for field in data:
        if field not in allowed_fields:
            errors[field] = f"Field '{field}' is not allowed"

    if not data:
        errors["body"] = "At least one field is required"

    username = None
    email = None

    if "username" in data:
        username = data["username"]

        if not isinstance(username, str):
            errors["username"] = "Username must be a string"
        else:
            username = username.strip()

            if not 3 <= len(username) <= 80:
                errors["username"] = (
                    "Username must be between 3 and 80 characters"
                )
            elif User.query.filter(
                User.username == username,
                User.id != g.user_id
            ).first() is not None:
                errors["username"] = "Username is already taken"

    if "email" in data:
        email = data["email"]

        if not isinstance(email, str):
            errors["email"] = "Email must be a string"
        else:
            email = email.strip()

            if (
                not email
                or len(email) > 255
                or email.count("@") != 1
                or "." not in email.split("@")[-1]
            ):
                errors["email"] = (
                    "A valid email address is required"
                )
            elif User.query.filter(
                User.email == email,
                User.id != g.user_id
            ).first() is not None:
                errors["email"] = "Email is already in use"

    if errors:
        return validation_error(errors)

    if "username" in data:
        user.username = username

    if "email" in data:
        user.email = email

    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify({
            "error": {
                "type": "conflict_error",
                "message": "Username or email is already in use"
            }
        }), 409

    return jsonify({
        "user": {
            "id": user.id,
            "username": user.username,
            "email": user.email
        }
    }), 200


# --------------------------------
# ADMIN-ONLY TEST ENDPOINT
# --------------------------------
@auth_bp.route("/admin/ping", methods=["GET"])
@require_auth
def admin_ping():
    user = db.session.get(User, g.user_id)

    if user is None or user.role != "admin":
        return jsonify({
            "error": {
                "type": "forbidden",
                "message": "Admin access required"
            }
        }), 403

    return jsonify({
        "message": "Admin access granted"
    }), 200
