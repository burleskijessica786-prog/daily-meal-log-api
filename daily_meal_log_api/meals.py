
from datetime import datetime
from flask import Blueprint, request, jsonify, g
from .extensions import db
from .models import MealLog
from .auth_decorators import require_auth

meals_bp = Blueprint("meals", __name__)


# Reusable validation error response
def validation_error(fields):
    return jsonify({
        "error": {
            "type": "validation_error",
            "message": "There were problems with your input",
            "fields": fields
        }
    }), 400


# Reusable not found error response
def not_found_error():
    return jsonify({
        "error": {
            "type": "not_found",
            "message": "Meal log not found"
        }
    }), 404


# CREATE a meal log
@meals_bp.route("/meal-logs", methods=["POST"])
@require_auth
def create_meal_log():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return validation_error({
            "body": "A valid JSON object is required"
        })

    errors = {}

    required_fields = ["description", "meal_time", "meal_type"]

    for field in required_fields:
        if field not in data or not data[field]:
            errors[field] = f"{field} is required"

    if "description" in data:
        if not isinstance(data["description"], str) or not data["description"].strip():
            errors["description"] = "description must be a non-empty string"

    if "meal_type" in data:
        if not isinstance(data["meal_type"], str) or not data["meal_type"].strip():
            errors["meal_type"] = "meal_type must be a non-empty string"

    meal_time = None

    if "meal_time" in data:
        if not isinstance(data["meal_time"], str):
            errors["meal_time"] = "meal_time must be a valid ISO 8601 date and time"
        else:
            try:
                meal_time = datetime.fromisoformat(data["meal_time"])
            except (ValueError, TypeError):
                errors["meal_time"] = "meal_time must be a valid ISO 8601 date and time"

    if "calories" in data:
        calories = data["calories"]
        if calories is not None and (
            isinstance(calories, bool) or not isinstance(calories, int) or calories < 0
        ):
            errors["calories"] = "calories must be a non-negative integer or null"

    if "serving_size" in data:
        if data["serving_size"] is not None and not isinstance(data["serving_size"], str):
            errors["serving_size"] = "serving_size must be a string or null"

    if errors:
        return validation_error(errors)

    meal_log = MealLog(
        user_id=g.user_id,
        description=data["description"].strip(),
        meal_time=meal_time,
        meal_type=data["meal_type"].strip(),
        calories=data.get("calories"),
        serving_size=data.get("serving_size")
    )

    db.session.add(meal_log)
    db.session.commit()

    return jsonify({
        "id": meal_log.id,
        "user_id": meal_log.user_id,
        "description": meal_log.description,
        "meal_time": meal_log.meal_time.isoformat(),
        "meal_type": meal_log.meal_type,
        "calories": meal_log.calories,
        "serving_size": meal_log.serving_size
    }), 201


# GET meal logs belonging to the logged-in user (paginated)
@meals_bp.route("/meal-logs", methods=["GET"])
@require_auth
def list_meal_logs():
    # Read and validate pagination parameters
    errors = {}

    try:
        page = int(request.args.get("page", 1))
    except ValueError:
        errors["page"] = "Page must be an integer"
        page = 1

    try:
        per_page = int(request.args.get("per_page", 20))
    except ValueError:
        errors["per_page"] = "per_page must be an integer"
        per_page = 20

    # Validate pagination ranges
    if page < 1:
        errors["page"] = "Page must be at least 1"

    if per_page < 1:
        errors["per_page"] = "per_page must be at least 1"
    elif per_page > 50:
        errors["per_page"] = "per_page cannot exceed 50"

    if errors:
        return validation_error(errors)

    # Query only the logged-in user's meal logs
    query = (
        MealLog.query
        .filter_by(user_id=g.user_id)
        .order_by(MealLog.id.asc())
    )

    # Count the user's meal logs
    total = query.count()

    # Calculate total pages
    pages = (total + per_page - 1) // per_page

    # Retrieve the requested page
    meals = (
        query
        .limit(per_page)
        .offset((page - 1) * per_page)
        .all()
    )

    # Format meal log results
    meal_logs = []

    for meal in meals:
        meal_logs.append({
            "id": meal.id,
            "user_id": meal.user_id,
            "description": meal.description,
            "meal_time": meal.meal_time.isoformat(),
            "meal_type": meal.meal_type,
            "calories": meal.calories,
            "serving_size": meal.serving_size
        })

    return jsonify({
        "meal_logs": meal_logs,
        "pagination": {
            "page": page,
            "per_page": per_page,
            "total": total,
            "pages": pages
        }
    }), 200

# GET one meal log by ID
@meals_bp.route("/meal-logs/<int:meal_log_id>", methods=["GET"])
@require_auth
def get_meal_log(meal_log_id):
    meal = MealLog.query.filter_by(id=meal_log_id).first()

    if meal is None or meal.user_id != g.user_id:
        return not_found_error()

    return jsonify({
        "meal_log": {
            "id": meal.id,
            "user_id": meal.user_id,
            "description": meal.description,
            "meal_time": meal.meal_time.isoformat(),
            "meal_type": meal.meal_type,
            "calories": meal.calories,
            "serving_size": meal.serving_size
        }
    }), 200

# UPDATE one meal log by ID
@meals_bp.route("/meal-logs/<int:meal_log_id>", methods=["PATCH"])
@require_auth
def update_meal_log(meal_log_id):
    meal = MealLog.query.filter_by(id=meal_log_id).first()

    if meal is None or meal.user_id != g.user_id:
        return not_found_error()

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return validation_error({
            "body": "A valid JSON object is required"
        })

    errors = {}

    if not data:
        errors["body"] = "At least one field must be provided"

    allowed_fields = {
        "description", "meal_time", "meal_type", "calories", "serving_size"
    }

    for field in data:
        if field not in allowed_fields:
            errors[field] = "This field cannot be updated"

    if "description" in data:
        if not isinstance(data["description"], str) or not data["description"].strip():
            errors["description"] = "description must be a non-empty string"

    if "meal_time" in data:
        if not isinstance(data["meal_time"], str):
            errors["meal_time"] = "meal_time must be a valid ISO 8601 date and time"
        else:
            try:
                datetime.fromisoformat(data["meal_time"])
            except (ValueError, TypeError):
                errors["meal_time"] = "meal_time must be a valid ISO 8601 date and time"

    if "meal_type" in data:
        if not isinstance(data["meal_type"], str) or not data["meal_type"].strip():
            errors["meal_type"] = "meal_type must be a non-empty string"

    if "calories" in data:
        calories = data["calories"]
        if calories is not None and (
            isinstance(calories, bool) or not isinstance(calories, int) or calories < 0
        ):
            errors["calories"] = "calories must be a non-negative integer or null"

    if "serving_size" in data:
        serving_size = data["serving_size"]
        if serving_size is not None and not isinstance(serving_size, str):
            errors["serving_size"] = "serving_size must be a string or null"

    if errors:
        return validation_error(errors)

    if "description" in data:
        meal.description = data["description"].strip()

    if "meal_time" in data:
        meal.meal_time = datetime.fromisoformat(data["meal_time"])

    if "meal_type" in data:
        meal.meal_type = data["meal_type"].strip()

    if "calories" in data:
        meal.calories = data["calories"]

    if "serving_size" in data:
        meal.serving_size = data["serving_size"]

    db.session.commit()

    return jsonify({
        "meal_log": {
            "id": meal.id,
            "user_id": meal.user_id,
            "description": meal.description,
            "meal_time": meal.meal_time.isoformat(),
            "meal_type": meal.meal_type,
            "calories": meal.calories,
            "serving_size": meal.serving_size
        }
    }), 200


# DELETE one meal log by ID
@meals_bp.route("/meal-logs/<int:meal_log_id>", methods=["DELETE"])
@require_auth
def delete_meal_log(meal_log_id):
    meal = MealLog.query.filter_by(id=meal_log_id).first()

    if meal is None or meal.user_id != g.user_id:
        return not_found_error()

    db.session.delete(meal)
    db.session.commit()

    return "", 204

