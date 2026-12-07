from uuid import uuid4
from flask import Blueprint, request, jsonify, session
from psycopg2.extras import Json

from backend.database import get_connection
from backend.grievance_pipeline import process_grievance

complaints = Blueprint("complaints", __name__)


# SUBMIT COMPLAINT

@complaints.route("/api/complaints", methods=["POST"])
def submit_complaint():

    if "user_id" not in session:
        return jsonify({"error": "Please sign in"}), 401

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Invalid request"}), 400

    title = str(data.get("title", "")).strip()
    description = str(data.get("description", "")).strip()
    location = str(data.get("location", "")).strip()
    language = str(data.get("language", "English")).strip()

    if not title or not description or not location:
        return jsonify({"error": "Complete all required fields"}), 400

    try:
        ai = process_grievance(description, language)
    except ValueError as error:
        return jsonify({"error": str(error)}), 400

    department = ai["predicted_department"].lower()

    reference_id = "CV-" + uuid4().hex[:12].upper()

    conn = get_connection()

    try:
        with conn.cursor() as cursor:

            cursor.execute("""
                INSERT INTO complaints (
                    reference_id,
                    user_id,
                    title,
                    description,
                    location,
                    language,
                    department,
                    translated_text,
                    priority_level,
                    priority_score,
                    priority_reasons,
                    emergency_flag
                )
                VALUES (
                    %s, %s, %s, %s, %s, %s,
                    %s, %s, %s, %s, %s, %s
                )
            """, (
                reference_id,
                session["user_id"],
                title,
                description,
                location,
                language,
                department,
                ai["translated_text"],
                ai["priority_level"],
                ai["priority_score"],
                Json(ai["priority_reasons"]),
                ai["emergency_flag"]
            ))

        conn.commit()

    finally:
        conn.close()

    return jsonify({
        "message": "Complaint submitted successfully",
        "reference_id": reference_id,
        "result": ai
    }), 201


# VIEW CITIZEN'S OWN COMPLAINTS

@complaints.route("/api/complaints/my", methods=["GET"])
def my_complaints():

    if "user_id" not in session:
        return jsonify({"error": "Please sign in"}), 401

    conn = get_connection()

    try:
        with conn.cursor() as cursor:

            cursor.execute("""
                SELECT * FROM complaints
                WHERE user_id = %s
                ORDER BY created_at DESC
            """, (session["user_id"],))

            records = cursor.fetchall()

    finally:
        conn.close()

    return jsonify(records)


# VIEW DEPARTMENT COMPLAINTS

@complaints.route("/api/admin/complaints", methods=["GET"])
def department_complaints():

    if not session.get("is_admin"):
        return jsonify({"error": "Admin sign-in required"}), 401

    conn = get_connection()

    try:
        with conn.cursor() as cursor:

            cursor.execute("""
                SELECT c.*, u.name AS citizen_name
                FROM complaints c
                JOIN users u ON c.user_id = u.id
                JOIN admins a ON c.department = a.department
                WHERE a.id = %s
                ORDER BY c.priority_score DESC,
                         c.created_at DESC
            """, (session["admin_id"],))

            records = cursor.fetchall()

    finally:
        conn.close()

    return jsonify(records)


# UPDATE COMPLAINT STATUS

@complaints.route(
    "/api/admin/complaints/<int:complaint_id>/status",
    methods=["PATCH"]
)
def update_status(complaint_id):

    if not session.get("is_admin"):
        return jsonify({"error": "Admin sign-in required"}), 401

    data = request.get_json(silent=True) or {}
    status = data.get("status")

    allowed_statuses = [
        "Received",
        "In review",
        "In progress",
        "Resolved"
    ]

    if status not in allowed_statuses:
        return jsonify({"error": "Invalid status"}), 400

    conn = get_connection()

    try:
        with conn.cursor() as cursor:

            cursor.execute("""
                UPDATE complaints
                SET status = %s,
                    updated_at = CURRENT_TIMESTAMP
                WHERE id = %s
                AND department = (
                    SELECT department FROM admins
                    WHERE id = %s
                )
            """, (
                status,
                complaint_id,
                session["admin_id"]
            ))

            if cursor.rowcount == 0:
                return jsonify({
                    "error": "Complaint not found"
                }), 404

        conn.commit()

    finally:
        conn.close()

    return jsonify({
        "message": "Status updated successfully"
    })