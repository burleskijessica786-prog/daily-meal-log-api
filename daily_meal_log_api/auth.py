
from flask import Blueprint, request, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
from sqlalchemy.exc import IntegrityError
from flask_jwt_extended import (
    create_access_token,
    jwt_required,
    get_jwt_identity,
)

from .extensions import db
from .models import User


auth_bp = Blueprint("auth", __name__)


# --------------------------------
# REGISTER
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

    if not all(
        isinstance(value, str)
        for value in [username, email, password]
    ):
        return jsonify({
            "error": "Username, email, and password are required"
        }), 400

    username = username.strip()
    email = email.strip().lower()

    if not 3 <= len(username) <= 80:
        return jsonify({
            "error": "Username must be between 3 and 80 characters"
        }), 400

    if (
        not 3 <= len(email) <= 255
        or "@" not in email
        or "." not in email.split("@")[-1]
    ):
        return jsonify({
            "error": "A valid email address is required"
        }), 400

    if not 8 <= len(password) <= 128:
        return jsonify({
            "error": "Password must be between 8 and 128 characters"
        }), 400

    if User.query.filter_by(username=username).first():
        return jsonify({
            "error": "Username already registered"
        }), 409

    if User.query.filter_by(email=email).first():
        return jsonify({
            "error": "Email already registered"
        }), 409

    new_user = User(
        username=username,
        email=email,
        password_hash=generate_password_hash(
            password,
            method="pbkdf2:sha256"
        )
    )

    db.session.add(new_user)

    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify({
            "error": "Username or email already registered"
        }), 409

    return jsonify({
        "message": "User registered successfully",
        "user": {
            "id": new_user.id,
            "username": new_user.username,
            "email": new_user.email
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
        or not password
    ):
        return jsonify({
            "error": "Identifier and password are required"
        }), 400

    identifier = identifier.strip()

    # Look up user by username
    user = User.query.filter_by(
        username=identifier
    ).first()

    # If username was not found, try email
    if user is None:
        user = User.query.filter_by(
            email=identifier.lower()
        ).first()

    # Check password against stored hash
    if user is None or not check_password_hash(
        user.password_hash,
        password
    ):
        return jsonify({
            "error": "Invalid credentials"
        }), 401

    # Generate JWT using the user ID as a string
    access_token = create_access_token(
        identity=str(user.id)
    )

    # Return JWT and safe user information
    return jsonify({
        "token": access_token,
        "user": {
            "id": user.id,
            "username": user.username,
            "email": user.email
        }
    }), 200


# --------------------------------
# PROTECTED USER PROFILE
# --------------------------------
@auth_bp.route("/me", methods=["GET"])
@jwt_required()
def get_me():
    # Read the authenticated user's ID from the JWT
    user_id = get_jwt_identity()

    # Look up user in the database
    user = db.session.get(User, int(user_id))

    if user is None:
        return jsonify({
            "error": "Invalid token"
        }), 401

    # Return only safe user information
    return jsonify({
        "user": {
            "id": user.id,
            "username": user.username,
            "email": user.email
        }
    }), 200
