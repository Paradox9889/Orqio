from flask import Blueprint, render_template

main_bp = Blueprint("main", __name__)

@main_bp.route("/")
def index():
    return "ClubStack is running ✅"

@main_bp.route("/health")
def health():
    return {"status": "ok", "message": "ClubStack backend is healthy"}