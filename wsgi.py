from dotenv import load_dotenv

# Load local environment variables when running outside Render
load_dotenv()

from daily_meal_log_api import create_app

app = create_app("prod")
