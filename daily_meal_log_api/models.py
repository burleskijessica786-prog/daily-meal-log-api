
from .extensions import db


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(255), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)

    # One user can have many meal logs
    meal_logs = db.relationship(
        "MealLog",
        backref="user",
        lazy=True
    )


class MealLog(db.Model):
    __tablename__ = "meal_logs"

    id = db.Column(db.Integer, primary_key=True)

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False
    )

    description = db.Column(db.String(255), nullable=False)
    meal_time = db.Column(db.DateTime, nullable=False)
    meal_type = db.Column(db.String(20), nullable=False)

    calories = db.Column(db.Integer, nullable=True)
    serving_size = db.Column(db.String(100), nullable=True)
