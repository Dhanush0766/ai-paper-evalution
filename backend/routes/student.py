from flask import Blueprint, request, jsonify
from bson import ObjectId
from datetime import datetime
from utils.db import get_collection
from utils.decorators import token_required, role_required

student_bp = Blueprint("student", __name__, url_prefix="/api/student")


def _serialize(doc):
    doc["_id"] = str(doc["_id"])
    return doc


# ─── View Published Results ───────────────────────────────────────────────────

@student_bp.route("/results", methods=["GET"])
@token_required
@role_required("student")
def my_results():
    student_id = request.current_user["sub"]
    user = get_collection("users").find_one({"_id": ObjectId(student_id)})
    reg_no = user.get("reg_no", "UNKNOWN_REG_NO")
    
    results = list(get_collection("results").find({
        "published": True,
        "$or": [
            {"student_id": student_id},
            {"reg_no": reg_no}
        ]
    }))
    return jsonify([_serialize(r) for r in results]), 200


@student_bp.route("/results/<result_id>", methods=["GET"])
@token_required
@role_required("student")
def result_detail(result_id):
    student_id = request.current_user["sub"]
    user = get_collection("users").find_one({"_id": ObjectId(student_id)})
    reg_no = user.get("reg_no", "UNKNOWN_REG_NO")

    result = get_collection("results").find_one({
        "_id": ObjectId(result_id),
        "published": True,
        "$or": [
            {"student_id": student_id},
            {"reg_no": reg_no}
        ]
    })
    if not result:
        return jsonify({"error": "Result not found or not yet published"}), 404
    return jsonify(_serialize(result)), 200


# ─── Revaluation ─────────────────────────────────────────────────────────────

@student_bp.route("/results/<result_id>/revaluation", methods=["POST"])
@token_required
@role_required("student")
def apply_revaluation(result_id):
    student_id = request.current_user["sub"]
    data = request.get_json(silent=True) or {}
    reason = data.get("reason", "").strip()

    if not reason:
        return jsonify({"error": "Please provide a reason for revaluation"}), 400

    results = get_collection("results")
    user = get_collection("users").find_one({"_id": ObjectId(student_id)})
    reg_no = user.get("reg_no", "UNKNOWN_REG_NO")

    result = results.find_one({
        "_id": ObjectId(result_id),
        "published": True,
        "$or": [
            {"student_id": student_id},
            {"reg_no": reg_no}
        ]
    })

    if not result:
        return jsonify({"error": "Result not found or not eligible"}), 404

    if result.get("revaluation_status") in ("pending", "in_review"):
        return jsonify({"error": "Revaluation already requested"}), 409

    revaluation_doc = {
        "result_id": result_id,
        "student_id": student_id,
        "exam_id": result["exam_id"],
        "reason": reason,
        "status": "pending",   # pending | in_review | completed
        "requested_at": datetime.utcnow(),
    }
    rv_col = get_collection("revaluations")
    rv_id = rv_col.insert_one(revaluation_doc).inserted_id

    results.update_one(
        {"_id": ObjectId(result_id)},
        {"$set": {"revaluation_status": "pending", "revaluation_id": str(rv_id)}}
    )
    return jsonify({"message": "Revaluation request submitted", "revaluation_id": str(rv_id)}), 201


@student_bp.route("/revaluations", methods=["GET"])
@token_required
@role_required("student")
def my_revaluations():
    student_id = request.current_user["sub"]
    rv_list = list(get_collection("revaluations").find({"student_id": student_id}))
    return jsonify([_serialize(r) for r in rv_list]), 200


# ─── Profile ─────────────────────────────────────────────────────────────────

@student_bp.route("/profile", methods=["GET"])
@token_required
@role_required("student")
def profile():
    student_id = request.current_user["sub"]
    user = get_collection("users").find_one(
        {"_id": ObjectId(student_id)},
        {"password": 0, "otp": 0}
    )
    if not user:
        return jsonify({"error": "User not found"}), 404
    return jsonify(_serialize(user)), 200
