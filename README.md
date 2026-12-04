# Daily Meal Log API

# Daily Meal Log API

A Flask REST API that allows registered users to securely create, view, update, and delete their personal daily meal logs.

## Project Status

The API includes:

- User registration and login
- JWT authentication
- User profile management
- Role-based authorization
- Personal meal-log CRUD operations
- Meal-log ownership protection
- Paginated meal-log listings
- SQLite support for local development
- PostgreSQL support through Docker Compose

## Technologies

- Python
- Flask
- Flask-SQLAlchemy
- Flask-Migrate
- Flask-JWT-Extended
- SQLite
- PostgreSQL
- Docker
- Docker Compose
- Git and GitHub

## Local Setup

### 1. Clone the repository

```bash
git clone https://github.com/burleskijessica786-prog/daily-meal-log-api.git
```

### 2. Enter the project folder

```bash
cd daily-meal-log-api
```

### 3. Create and activate a virtual environment

```bash
python3 -m venv venv315
source venv315/bin/activate
```

### 4. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 5. Configure environment variables

Create a private `.env` file:

```bash
cp .env.example .env
```

For local development without Docker, configure the following database URL in `.env`:

```dotenv
DATABASE_URL=sqlite:///dev.db
```

Set `JWT_SECRET` to your own secure secret.

For Docker Compose, use the PostgreSQL database URL provided in `.env.example` instead.

Never commit your real `.env` file or expose your application secrets.

### 6. Apply database migrations

```bash
python -m flask --app wsgi:app db upgrade
```

### 7. Run the application

```bash
python -m flask --app wsgi:app run --port 5000
```

The local API will be available at:

`http://127.0.0.1:5000`

## Docker Compose Setup

The project can also run using Docker Compose with a PostgreSQL database.

### Prerequisites

- Git
- Docker Desktop
- Docker Compose

### 1. Clone the repository

```bash
git clone https://github.com/burleskijessica786-prog/daily-meal-log-api.git
cd daily-meal-log-api
```

### 2. Configure environment variables

Create a private environment file:

```bash
cp .env.example .env
```

Edit `.env` and replace the placeholder JWT secret and database password with your own secure values.

Make sure the password in `POSTGRES_PASSWORD` matches the password in `DATABASE_URL`.

The `.env` file contains private credentials and must never be committed to Git.

### 3. Build and start the containers

```bash
docker compose up --build -d
```

This starts the Flask API and PostgreSQL database. The web service waits for the database health check before starting.

### 4. Apply database migrations

```bash
docker compose exec web python -m flask --app wsgi:app db upgrade
```

### 5. Verify the API

```bash
curl -i http://localhost:8000/health
```

A successful response returns HTTP 200:

```json
{"status":"ok"}
```

### 6. View container status and logs

```bash
docker compose ps
docker compose logs web
```

### 7. Stop the application

```bash
docker compose down
```

The PostgreSQL database uses a named Docker volume so its data persists when the containers are stopped. Removing the containers does not remove this volume.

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

## Security

The API includes the following security protections:

- Passwords are stored as hashes.
- JWT authentication protects private endpoints.
- Role-based authorization restricts admin endpoints.
- Meal-log ownership is enforced.
- Users cannot access or modify another user's meal logs.
- Missing and unauthorized meal-log records return the same 404 response to protect user privacy.
- Secrets and local database files are excluded from Git.

## Project Structure

```text
daily-meal-log-api/
│
├── daily_meal_log_api/
│   ├── __init__.py
│   ├── auth.py
│   ├── auth_decorators.py
│   ├── config.py
│   ├── extensions.py
│   ├── main.py
│   ├── meals.py
│   └── models.py
│
├── migrations/
├── .dockerignore
├── .env.example
├── .gitignore
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── README.md
└── wsgi.py
```

## Development

The project uses the Flask application factory pattern and Flask blueprints to organize application components and routes.

Flask-Migrate manages database schema changes through migrations.

The API is designed around user-owned daily meal logs, with authentication, authorization, validation, and ownership checks protecting user data.