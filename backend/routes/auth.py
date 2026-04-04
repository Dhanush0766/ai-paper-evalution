from flask import Blueprint, request, jsonify
from datetime import datetime
from utils.db import get_collection
from utils.auth_utils import (
    verify_password, generate_token, generate_otp, otp_expiry
)
from services.email_service import send_otp_email

auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")

# Roles that require OTP
OTP_ROLES = {"faculty", "admin"}


@auth_bp.route("/login", methods=["POST"])
def login():
    """
    Step 1: Validate credentials.
    - Students → return JWT immediately.
    - Faculty/Admin → generate OTP, send via email, return pending status.
    """
    data = request.get_json(silent=True) or {}
    email = data.get("email", "").strip().lower()
    password = data.get("password", "")

    if not email or not password:
        return jsonify({"error": "Email and password are required"}), 400

    users = get_collection("users")
    user = users.find_one({"email": email})

    if not user or not verify_password(password, user["password"]):
        return jsonify({"error": "Invalid email or password"}), 401

    role = user.get("role", "student")

    if role in OTP_ROLES:
        # Generate and store OTP
        otp = generate_otp()
        expiry = otp_expiry()
        users.update_one(
            {"_id": user["_id"]},
            {"$set": {"otp": otp, "otp_expiry": expiry, "otp_verified": False}}
        )
        sent = send_otp_email(user["email"], otp, user.get("name", "User"))
        if not sent:
            return jsonify({"error": "Failed to send OTP. Please try again."}), 500

        return jsonify({
            "status": "otp_required",
            "message": f"OTP sent to {user['email']}",
            "email": user["email"]
        }), 200
    else:
        # Student — direct JWT
        token = generate_token(str(user["_id"]), role)
        return jsonify({
            "status": "success",
            "token": token,
            "role": role,
            "name": user.get("name", ""),
        }), 200


@auth_bp.route("/register", methods=["POST"])
def register():
    """Register a new user."""
    from utils.auth_utils import hash_password
    data = request.get_json(silent=True) or {}
    name = data.get("name", "").strip()
    email = data.get("email", "").strip().lower()
    password = data.get("password", "")
    role = data.get("role", "student")

    if not name or not email or not password:
        return jsonify({"error": "Name, email, and password are required"}), 400

    if role not in ["student", "faculty", "admin"]:
        return jsonify({"error": "Invalid role"}), 400

    users = get_collection("users")
    if users.find_one({"email": email}):
        return jsonify({"error": "Email is already registered"}), 400

    new_user = {
        "name": name,
        "email": email,
        "password": hash_password(password),
        "role": role,
        "created_at": datetime.utcnow()
    }
    
    # Add registration specific fields
    if role == "student":
        new_user["reg_no"] = f"REG{datetime.utcnow().strftime('%Y%H%M%S')}"
        new_user["department"] = "General"
    elif role == "faculty":
        new_user["department"] = "Computer Science"
        
    users.insert_one(new_user)
    return jsonify({"status": "success", "message": "Registration successful. You can now login."}), 201


@auth_bp.route("/verify-otp", methods=["POST"])
def verify_otp():
    """Step 2: Verify OTP for Faculty/Admin and return JWT."""
    data = request.get_json(silent=True) or {}
    email = data.get("email", "").strip().lower()
    otp_input = data.get("otp", "").strip()

    if not email or not otp_input:
        return jsonify({"error": "Email and OTP are required"}), 400

    users = get_collection("users")
    user = users.find_one({"email": email})

    if not user:
        return jsonify({"error": "User not found"}), 404

    stored_otp = user.get("otp")
    expiry = user.get("otp_expiry")

    if not stored_otp or not expiry:
        return jsonify({"error": "No OTP found. Please login again."}), 400

    if datetime.utcnow() > expiry:
        return jsonify({"error": "OTP has expired. Please login again."}), 400

    if otp_input != stored_otp:
        return jsonify({"error": "Incorrect OTP"}), 401

    # Clear OTP
    users.update_one(
        {"_id": user["_id"]},
        {"$unset": {"otp": "", "otp_expiry": ""}, "$set": {"otp_verified": True}}
    )

    token = generate_token(str(user["_id"]), user["role"])
    return jsonify({
        "status": "success",
        "token": token,
        "role": user["role"],
        "name": user.get("name", ""),
    }), 200


@auth_bp.route("/resend-otp", methods=["POST"])
def resend_otp():
    """Resend OTP to registered email for Faculty/Admin."""
    data = request.get_json(silent=True) or {}
    email = data.get("email", "").strip().lower()

    users = get_collection("users")
    user = users.find_one({"email": email})

    if not user or user.get("role") not in OTP_ROLES:
        return jsonify({"error": "User not found or not eligible for OTP"}), 404

    otp = generate_otp()
    expiry = otp_expiry()
    users.update_one(
        {"_id": user["_id"]},
        {"$set": {"otp": otp, "otp_expiry": expiry}}
    )
    sent = send_otp_email(user["email"], otp, user.get("name", "User"))
    if not sent:
        return jsonify({"error": "Failed to send OTP"}), 500

    return jsonify({"message": "OTP resent successfully"}), 200


@auth_bp.route("/me", methods=["GET"])
def me():
    """Get current user info from token — used by frontend to restore session."""
    from utils.auth_utils import decode_token
    auth_header = request.headers.get("Authorization", "")
    if not auth_header.startswith("Bearer "):
        return jsonify({"error": "Unauthorized"}), 401
    payload = decode_token(auth_header.split(" ", 1)[1])
    if "error" in payload:
        return jsonify({"error": payload["error"]}), 401
    return jsonify(payload), 200
