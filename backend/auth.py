from flask import Blueprint, request, jsonify, session
from werkzeug.security import generate_password_hash, check_password_hash
from psycopg2 import IntegrityError

from backend.database import get_connection

auth = Blueprint("auth", __name__)


# CITIZEN REGISTRATION

@auth.route("/api/register", methods=["POST"])
def register():

    data = request.get_json(silent=True) or {}

    name = str(data.get("name", "")).strip()
    email = str(data.get("email", "")).strip().lower()
    password = str(data.get("password", ""))

    if not name or not email or not password:
        return jsonify({"error": "All fields are required"}), 400

    if "@" not in email:
        return jsonify({"error": "Enter a valid email address"}), 400

    if len(password) < 8:
        return jsonify({
            "error": "Use at least 8 characters for your password"
        }), 400

    conn = get_connection()

    try:
        with conn.cursor() as cursor:

            cursor.execute("""
                INSERT INTO users (name, email, password)
                VALUES (%s, %s, %s)
            """, (
                name,
                email,
                generate_password_hash(password)
            ))

        conn.commit()

    except IntegrityError:
        conn.rollback()

        return jsonify({
            "error": "Email already registered"
        }), 409

    finally:
        conn.close()

    return jsonify({
        "message": "Registration successful"
    }), 201


# CITIZEN LOGIN

@auth.route("/api/login", methods=["POST"])
def login():

    data = request.get_json(silent=True) or {}

    email = str(data.get("email", "")).strip().lower()
    password = str(data.get("password", ""))

    conn = get_connection()

    try:
        with conn.cursor() as cursor:

            cursor.execute("""
                SELECT * FROM users WHERE email = %s
            """, (email,))

            user = cursor.fetchone()

    finally:
        conn.close()

    if not user or not check_password_hash(
        user["password"], password
    ):
        return jsonify({
            "error": "Invalid email or password"
        }), 401

    session.clear()

    session["user_id"] = user["id"]
    session["name"] = user["name"]
    session["email"] = user["email"]

    return jsonify({
        "message": "Login successful",
        "user": {
            "name": user["name"],
            "email": user["email"]
        }
    })


# CITIZEN SESSION

@auth.route("/api/me", methods=["GET"])
def current_user():

    if "user_id" not in session:
        return jsonify({
            "error": "Please sign in"
        }), 401

    return jsonify({
        "id": session["user_id"],
        "name": session["name"],
        "email": session["email"]
    })


# CITIZEN LOGOUT

@auth.route("/api/logout", methods=["POST"])
def logout():

    session.clear()

    return jsonify({
        "message": "Signed out successfully"
    })


# DEPARTMENT ADMIN LOGIN

@auth.route("/api/admin/login", methods=["POST"])
def admin_login():

    data = request.get_json(silent=True) or {}

    email = str(data.get("email", "")).strip().lower()
    password = str(data.get("password", ""))

    conn = get_connection()

    try:
        with conn.cursor() as cursor:

            cursor.execute("""
                SELECT * FROM admins WHERE email = %s
            """, (email,))

            admin = cursor.fetchone()

    finally:
        conn.close()

    if not admin or not check_password_hash(
        admin["password"], password
    ):
        return jsonify({
            "error": "Invalid admin email or password"
        }), 401

    session.clear()

    session["is_admin"] = True
    session["admin_id"] = admin["id"]
    session["admin_name"] = admin["name"]
    session["department"] = admin["department"]

    return jsonify({
        "message": "Admin login successful",
        "department": admin["department"]
    })


# ADMIN SESSION

@auth.route("/api/admin/me", methods=["GET"])
def admin_session():

    if not session.get("is_admin"):
        return jsonify({
            "error": "Admin sign-in required"
        }), 401

    return jsonify({
        "is_admin": True,
        "id": session["admin_id"],
        "name": session["admin_name"],
        "department": session["department"]
    })


# ADMIN LOGOUT

@auth.route("/api/admin/logout", methods=["POST"])
def admin_logout():

    session.clear()

    return jsonify({
        "message": "Signed out successfully"
    })