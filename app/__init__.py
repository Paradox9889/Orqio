from flask import Flask
from dotenv import load_dotenv
from supabase import create_client, Client
import os

# Load environment variables from .env file
load_dotenv()

# Initialize Supabase client
supabase: Client = create_client(
    os.getenv("SUPABASE_URL"),
    os.getenv("SUPABASE_KEY")
)

def create_app():
    app = Flask(__name__, template_folder="../templates", static_folder="../static")
    app.secret_key = os.getenv("FLASK_SECRET_KEY")

    # Register blueprints (routes)
    from app.routes.main import main_bp
    from app.routes.onboarding import onboarding_bp
    from app.webhooks.mpesa import mpesa_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(onboarding_bp)
    app.register_blueprint(mpesa_bp)

    return app