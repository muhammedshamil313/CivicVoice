import os
from pathlib import Path

from flask import (
    Flask,
    request,
    jsonify,
    send_from_directory,
    session,
    redirect
)

from flask_cors import CORS

from backend.database import initialize_database
from backend.auth import auth
from backend.complaints import complaints
from backend.grievance_pipeline import process_grievance


# PROJECT CONFIGURATION

BASE_DIR = Path(__file__).resolve().parent.parent
FRONTEND_DIR = BASE_DIR / "frontend"


# FLASK APPLICATION

app = Flask(__name__, static_folder=None)

CORS(app)


# SESSION SECURITY

app.config["SECRET_KEY"] = (
    os.environ.get("SECRET_KEY") or os.urandom(32)
)

app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"

app.config["SESSION_COOKIE_SECURE"] = (
    os.environ.get("RENDER") == "true"
)


# REGISTER API BLUEPRINTS

app.register_blueprint(auth)
app.register_blueprint(complaints)


# INITIALIZE POSTGRESQL DATABASE

if os.environ.get("DATABASE_URL"):
    initialize_database()


# HOMEPAGE

@app.route("/")
def home():

    return send_from_directory(
        FRONTEND_DIR,
        "index.html"
    )


# HEALTH CHECK

@app.route("/health")
def health():

    return jsonify({
        "message": "CivicVoice AI API is running",
        "status": "success"
    })


# SERVE FRONTEND FILES

@app.route("/<path:filename>")
def frontend_files(filename):

    allowed_files = {
        "index.html",
        "about.html",
        "login.html",
        "register.html",
        "submit.html",
        "submissions.html",
        "admin-login.html",
        "admin.html",
        "css/style.css",
        "js/app.js",
        "js/admin-login.js",
        "js/admin.js",
        "images/civicvoice-resolved-icon.svg"
    }

    if filename not in allowed_files:
        return "Page not available", 404


    # PROTECT CITIZEN PAGES

    if filename in {"submit.html", "submissions.html"}:

        if "user_id" not in session:
            return redirect("/login.html")


    # PROTECT ADMIN DASHBOARD

    if filename in {"admin.html", "js/admin.js"}:

        if not session.get("is_admin"):
            return redirect("/admin-login.html")


    return send_from_directory(
        FRONTEND_DIR,
        filename
    )


# AI COMPLAINT ANALYSIS API

@app.route("/api/analyze", methods=["POST"])
def analyze():

    if "user_id" not in session:

        return jsonify({
            "error": "Please sign in before submitting a complaint"
        }), 401

    try:

        data = request.get_json(silent=True)

        if not isinstance(data, dict):

            return jsonify({
                "error": "Request data is required"
            }), 400

        complaint = data.get("description", "")
        language = data.get("language", "English")

        if not isinstance(complaint, str) or not complaint.strip():

            return jsonify({
                "error": "Complaint description is required"
            }), 400

        if not isinstance(language, str):

            return jsonify({
                "error": "Invalid language"
            }), 400

        result = process_grievance(
            complaint.strip(),
            language
        )

        return jsonify({
            "status": "success",
            "result": result
        }), 200

    except ValueError as error:

        return jsonify({
            "status": "error",
            "error": str(error)
        }), 400

    except Exception:

        app.logger.exception(
            "Complaint analysis failed"
        )

        return jsonify({
            "status": "error",
            "error": "Complaint analysis failed"
        }), 500


# RUN APPLICATION LOCALLY

if __name__ == "__main__":

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False
    )