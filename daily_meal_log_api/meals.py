
from datetime import datetime

from flask import Blueprint, request, jsonify, g

from .extensions import db
from .models import MealLog, User
from .auth_decorators import require_auth


meals_bp = Blueprint("meals", __name__)


# --------------------------------
# CREATE A MEAL LOG
# --------------------------------
@meals_bp.route("/meal-logs", methods=["POST"])
@require_auth
def create_meal_log():
    # Get the authenticated user ID from the custom decorator
    user_id = g.user_id

    # Confirm the user still exists
    user = db.session.get(User, user_id)

    if user is None:
        return jsonify({
            "error": "Invalid token"
        }), 401

    # Read the incoming JSON
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "error": "A valid JSON object is required"
        }), 400

    # Validate description
    description = data.get("description")

    if (
        not isinstance(description, str)
        or not description.strip()
        or len(description.strip()) > 255
    ):
        return jsonify({
            "error": "Description is required and must be 255 characters or fewer"
        }), 400

    description = description.strip()

    # Validate meal type
    meal_type = data.get("meal_type")
    allowed_types = {"breakfast", "lunch", "dinner", "snack"}

    if (
        not isinstance(meal_type, str)
        or meal_type.strip().lower() not in allowed_types
    ):
        return jsonify({
            "error": "Meal type must be breakfast, lunch, dinner, or snack"
        }), 400

    meal_type = meal_type.strip().lower()

    # Validate meal time in ISO 8601 format
    meal_time = data.get("meal_time")

    if not isinstance(meal_time, str):
        return jsonify({
            "error": "Meal time must be a valid ISO 8601 datetime"
        }), 400

    try:
        parsed_meal_time = datetime.fromisoformat(meal_time)
    except ValueError:
        return jsonify({
            "error": "Meal time must be a valid ISO 8601 datetime"
        }), 400

    # Validate optional calories
    calories = data.get("calories")

    if calories is not None:
        if type(calories) is not int or calories < 0:
            return jsonify({
                "error": "Calories must be a non-negative integer"
            }), 400

    # Validate optional serving size
    serving_size = data.get("serving_size")

    if serving_size is not None:
        if (
            not isinstance(serving_size, str)
            or not serving_size.strip()
            or len(serving_size.strip()) > 100
        ):
            return jsonify({
                "error": "Serving size must be a non-empty string of 100 characters or fewer"
            }), 400

        serving_size = serving_size.strip()

    # Never accept user_id from the request body
    # Ownership always comes from the verified JWT
    new_meal = MealLog(
        user_id=user_id,
        description=description,
        meal_time=parsed_meal_time,
        meal_type=meal_type,
        calories=calories,
        serving_size=serving_size
    )

    db.session.add(new_meal)
    db.session.commit()

    # Return the newly created meal log
    return jsonify({
        "meal_log": {
            "id": new_meal.id,
            "user_id": new_meal.user_id,
            "description": new_meal.description,
            "meal_time": new_meal.meal_time.isoformat(),
            "meal_type": new_meal.meal_type,
            "calories": new_meal.calories,
            "serving_size": new_meal.serving_size
        }
    }), 201


# --------------------------------
# LIST THE CURRENT USER'S MEAL LOGS
# --------------------------------
@meals_bp.route("/meal-logs", methods=["GET"])
@require_auth
def list_meal_logs():
    # Get user ID from the verified token
    user_id = g.user_id

    # Retrieve only this user's meals
    meals = (
        MealLog.query
        .filter_by(user_id=user_id)
        .order_by(MealLog.meal_time.desc())
        .all()
    )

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
        "meal_logs": meal_logs
    }), 200


# --------------------------------
# GET ONE MEAL LOG
# --------------------------------
@meals_bp.route("/meal-logs/<int:meal_log_id>", methods=["GET"])
@require_auth
def get_meal_log(meal_log_id):
    # Get authenticated user ID from the verified JWT
    user_id = g.user_id

    # Find the meal only if this user owns it
    meal = MealLog.query.filter_by(
        id=meal_log_id,
        user_id=user_id
    ).first()

    # Return 404 for both missing meals and other users' meals
    if meal is None:
        return jsonify({
            "error": "Meal log not found"
        }), 404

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
