
from functools import wraps

import jwt
from flask import current_app, g, jsonify, request


def require_auth(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        auth_header = request.headers.get("Authorization", "")
        parts = auth_header.split()

        if len(parts) != 2 or parts[0] != "Bearer":
            return jsonify({"error": "Unauthorized"}), 401

        token = parts[1]

        try:
            payload = jwt.decode(
                token,
                current_app.config["JWT_SECRET_KEY"],
                algorithms=["HS256"],
                options={"require": ["sub", "exp"]}
            )

            subject = payload["sub"]

            if not isinstance(subject, str) or not subject.isdecimal():
                return jsonify({"error": "Unauthorized"}), 401

            user_id = int(subject)

            if user_id <= 0:
                return jsonify({"error": "Unauthorized"}), 401

            g.user_id = user_id

        except jwt.ExpiredSignatureError:
            # Validly signed token whose expiration has passed
            return jsonify({"error": "Token expired"}), 401

        except (jwt.InvalidTokenError, ValueError, TypeError, KeyError):
            # Tampered, malformed, or otherwise invalid token
            return jsonify({"error": "Unauthorized"}), 401

        return fn(*args, **kwargs)

    return wrapper
