
from flask import Blueprint, request, jsonify, g
from flask_jwt_extended import create_access_token
from werkzeug.security import generate_password_hash, check_password_hash
from sqlalchemy.exc import IntegrityError

from .extensions import db
from .models import User
from .auth_decorators import require_auth


auth_bp = Blueprint("auth", __name__)


# --------------------------------
# REGISTER A NEW USER
# --------------------------------
@auth_bp.route("/register", methods=["POST"])
def register():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "error": "A valid JSON object is required"
        }), 400

    username = data.get("username")
    email = data.get("email")
    password = data.get("password")

    if not isinstance(username, str):
        return jsonify({"error": "Username is required"}), 400

    username = username.strip()

    if len(username) < 3 or len(username) > 80:
        return jsonify({
            "error": "Username must be between 3 and 80 characters"
        }), 400

    if not isinstance(email, str):
        return jsonify({"error": "Email is required"}), 400

    email = email.strip()

    if (
        not email
        or len(email) > 255
        or email.count("@") != 1
        or "." not in email.split("@")[-1]
    ):
        return jsonify({
            "error": "A valid email address is required"
        }), 400

    if not isinstance(password, str) or len(password) < 8:
        return jsonify({
            "error": "Password must be at least 8 characters"
        }), 400

    if User.query.filter_by(username=username).first():
        return jsonify({
            "error": "Username is already taken"
        }), 409

    if User.query.filter_by(email=email).first():
        return jsonify({
            "error": "Email is already in use"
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
            "error": "Username or email is already in use"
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
        return jsonify({
            "error": "A valid JSON object is required"
        }), 400

    identifier = data.get("identifier")
    password = data.get("password")

    if (
        not isinstance(identifier, str)
        or not identifier.strip()
        or not isinstance(password, str)
    ):
        return jsonify({
            "error": "Invalid credentials"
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
            "error": "Invalid credentials"
        }), 401

    access_token = create_access_token(
        identity=str(user.id),
        additional_claims={"role": "user"}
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
            "error": "Invalid token"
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
            "error": "Invalid token"
        }), 401

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "error": "A valid JSON object is required"
        }), 400

    # Only public profile fields can be updated
    allowed_fields = {"username", "email"}

    # Reject any forbidden field before applying changes
    for field in data:
        if field not in allowed_fields:
            return jsonify({
                "error": f"Field '{field}' is not allowed"
            }), 400

    if not data:
        return jsonify({
            "error": "At least one field is required"
        }), 400

    # Validate username and check uniqueness
    if "username" in data:
        username = data["username"]

        if not isinstance(username, str):
            return jsonify({
                "error": "Username must be a string"
            }), 400

        username = username.strip()

        if not 3 <= len(username) <= 80:
            return jsonify({
                "error": "Username must be between 3 and 80 characters"
            }), 400

        existing_user = User.query.filter(
            User.username == username,
            User.id != g.user_id
        ).first()

        if existing_user is not None:
            return jsonify({
                "error": "Username is already taken"
            }), 400

    # Validate email and check uniqueness
    if "email" in data:
        email = data["email"]

        if not isinstance(email, str):
            return jsonify({
                "error": "Email must be a string"
            }), 400

        email = email.strip()

        if (
            not email
            or len(email) > 255
            or email.count("@") != 1
            or "." not in email.split("@")[-1]
        ):
            return jsonify({
                "error": "A valid email address is required"
            }), 400

        existing_user = User.query.filter(
            User.email == email,
            User.id != g.user_id
        ).first()

        if existing_user is not None:
            return jsonify({
                "error": "Email is already in use"
            }), 400

    # Apply changes only after all checks pass
    if "username" in data:
        user.username = username

    if "email" in data:
        user.email = email

    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify({
            "error": "Username or email is already in use"
        }), 400

    # Never expose password_hash or other sensitive fields
    return jsonify({
        "user": {
            "id": user.id,
            "username": user.username,
            "email": user.email
        }
    }), 200
