from functools import wraps
from flask import request, jsonify
from utils.auth_utils import decode_token


def token_required(f):
    """JWT auth decorator — validates Bearer token from Authorization header."""
    @wraps(f)
    def decorated(*args, **kwargs):
        auth_header = request.headers.get("Authorization", "")
        if not auth_header.startswith("Bearer "):
            return jsonify({"error": "Authorization token missing"}), 401
        token = auth_header.split(" ", 1)[1]
        payload = decode_token(token)
        if "error" in payload:
            return jsonify({"error": payload["error"]}), 401
        request.current_user = payload
        return f(*args, **kwargs)
    return decorated


def role_required(*roles):
    """Role-based access decorator. Must be used AFTER @token_required."""
    def decorator(f):
        @wraps(f)
        def decorated(*args, **kwargs):
            user_role = getattr(request, "current_user", {}).get("role", "")
            if user_role not in roles:
                return jsonify({"error": "Access denied: insufficient permissions"}), 403
            return f(*args, **kwargs)
        return decorated
    return decorator
