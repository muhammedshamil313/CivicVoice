import os
from backend.auth import auth
from flask import session
from pathlib import Path
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS

from backend.grievance_pipeline import process_grievance

BASE_DIR = Path(__file__).resolve().parent.parent
FRONTEND_DIR = BASE_DIR / "frontend"

app = Flask(__name__, static_folder=None)
CORS(app)

app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY") or os.urandom(32)

app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
app.config["SESSION_COOKIE_SECURE"] = os.environ.get("RENDER") == "true"

app.register_blueprint(auth)


@app.route("/")
def home():
    return send_from_directory(FRONTEND_DIR, "index.html")


@app.route("/health")
def health():
    return jsonify({
        "message": "CivicVoice AI API is running",
        "status": "success"
    })


@app.route("/<path:filename>")
def frontend_files(filename):
    allowed_files = {
        "index.html",
        "about.html",
        "login.html",
        "register.html",
        "submit.html",
        "submissions.html",
        "css/style.css",
        "js/app.js",
        "images/civicvoice-resolved-icon.svg"
    }

    if filename not in allowed_files:
        return "Page not available", 404

    if filename in {"submit.html", "submissions.html"}:
        if "user_id" not in session:
            from flask import redirect
            return redirect("/login.html")

    return send_from_directory(FRONTEND_DIR, filename)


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

        result = process_grievance(complaint.strip(), language)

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
        app.logger.exception("Complaint analysis failed")
        return jsonify({
            "status": "error",
            "error": "Complaint analysis failed"
        }), 500


if __name__ == "__main__":
    app.run(port=5000)