# Daily Meal Log API

A Flask REST API that allows registered users to securely create, view, update, and delete their daily meal logs.

## Project Status

The API includes user registration, login, JWT authentication, profile management, role-based authorization, and personal meal-log management.

## Technologies

- Python 3.15.2
- Flask
- Flask-SQLAlchemy
- Flask-Migrate
- Flask-JWT-Extended
- SQLite
- Git

## Local Setup

1. Clone the repository:

   ```bash
   git clone https://github.com/burleskijessica786-prog/daily-meal-log-api.git
   ```

2. Enter the project folder:

   ```bash
   cd daily-meal-log-api
   ```

3. Create and activate a virtual environment:

   ```bash
   python3 -m venv venv315
   source venv315/bin/activate
   ```

4. Install dependencies:

   ```bash
   python -m pip install -r requirements.txt
   ```

5. Create a private `.env` file using `.env.example` as a guide.

   Configure:
   - `DATABASE_URL`
   - `JWT_SECRET`

   Never commit your real `.env` file.

6. Initialize the database by applying migrations:

   ```bash
   python -m flask --app wsgi:app db upgrade
   ```

7. Run the application:

   ```bash
   python -m flask --app wsgi:app run --port 5000
   ```


## API Endpoints

### Authentication and Profile

| Method | Endpoint | Description |
|---|---|---|
| POST | `/register` | Register a user |
| POST | `/login` | Log in and receive a JWT |
| GET | `/me` | View the authenticated user's profile |
| PATCH | `/me` | Update the authenticated user's profile |
| GET | `/admin/ping` | Admin-only authorization check |

### Meal Logs

| Method | Endpoint | Description |
|---|---|---|
| POST | `/meal-logs` | Create a meal log |
| GET | `/meal-logs` | List personal meal logs with pagination |
| GET | `/meal-logs/<id>` | Retrieve one meal log |
| PATCH | `/meal-logs/<id>` | Update a meal log |
| DELETE | `/meal-logs/<id>` | Delete a meal log |

Meal-log endpoints require JWT authentication. Users can only access their own records.

## Project Structure

- `daily_meal_log_api/` — Main Flask application package
  - `__init__.py` — Application factory
  - `auth.py` — Registration, login, and profile routes
  - `auth_decorators.py` — Authentication and authorization
  - `config.py` — Application configuration
  - `extensions.py` — Database and migration extensions
  - `main.py` — Health endpoint
  - `meals.py` — Meal-log endpoints
  - `models.py` — Database models
- `migrations/` — Database migration files
- `instance/` — Local SQLite databases
- `wsgi.py` — Application entry point
- `requirements.txt` — Project dependencies
- `.env.example` — Environment variable template

## Security

- Passwords are stored as hashes.
- JWT authentication protects private endpoints.
- Role-based authorization restricts admin endpoints.
- Meal-log ownership is enforced.
- Missing and unauthorized meal-log records return the same 404 response to protect user privacy.
- Secrets and local databases are excluded from Git.

## Development

The project uses the Flask application factory pattern and Flask blueprints to organize routes and application components.