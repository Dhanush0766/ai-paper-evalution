from flask import Blueprint, request, jsonify
from bson import ObjectId
from datetime import datetime
import os
from utils.db import get_collection
from utils.auth_utils import hash_password
from utils.decorators import token_required, role_required

admin_bp = Blueprint("admin", __name__, url_prefix="/api/admin")


def _serialize(doc: dict) -> dict:
    doc["_id"] = str(doc["_id"])
    return doc


# ─── Dashboard Stats ──────────────────────────────────────────────────────────

@admin_bp.route("/stats", methods=["GET"])
@token_required
@role_required("admin")
def stats():
    db_exams = get_collection("exams")
    db_users = get_collection("users")
    db_submissions = get_collection("submissions")
    db_results = get_collection("results")
    return jsonify({
        "total_exams": db_exams.count_documents({}),
        "total_faculty": db_users.count_documents({"role": "faculty"}),
        "total_students": db_users.count_documents({"role": "student"}),
        "total_submissions": db_submissions.count_documents({}),
        "evaluated": db_results.count_documents({"status": "evaluated"}),
        "published": db_results.count_documents({"published": True}),
    }), 200


# ─── Faculty Management ───────────────────────────────────────────────────────

@admin_bp.route("/faculty", methods=["GET"])
@token_required
@role_required("admin")
def list_faculty():
    users = get_collection("users")
    faculty = list(users.find({"role": "faculty"}, {"password": 0, "otp": 0}))
    return jsonify([_serialize(f) for f in faculty]), 200


@admin_bp.route("/faculty", methods=["POST"])
@token_required
@role_required("admin")
def create_faculty():
    data = request.get_json(silent=True) or {}
    required = ["name", "email", "password", "department"]
    for field in required:
        if not data.get(field):
            return jsonify({"error": f"'{field}' is required"}), 400

    users = get_collection("users")
    if users.find_one({"email": data["email"].lower()}):
        return jsonify({"error": "Email already registered"}), 409

    doc = {
        "name": data["name"],
        "email": data["email"].strip().lower(),
        "password": hash_password(data["password"]),
        "department": data["department"],
        "role": "faculty",
        "created_at": datetime.utcnow(),
    }
    result = users.insert_one(doc)
    return jsonify({"message": "Faculty created", "id": str(result.inserted_id)}), 201


@admin_bp.route("/faculty/<faculty_id>", methods=["DELETE"])
@token_required
@role_required("admin")
def delete_faculty(faculty_id):
    users = get_collection("users")
    res = users.delete_one({"_id": ObjectId(faculty_id), "role": "faculty"})
    if res.deleted_count == 0:
        return jsonify({"error": "Faculty not found"}), 404
    return jsonify({"message": "Faculty deleted"}), 200

@admin_bp.route("/faculty/<faculty_id>", methods=["PUT"])
@token_required
@role_required("admin")
def update_faculty(faculty_id):
    data = request.get_json(silent=True) or {}
    updates = {}
    for field in ["name", "email", "department"]:
        if field in data:
            if field == "email":
                updates[field] = data[field].strip().lower()
            else:
                updates[field] = data[field]
                
    if not updates:
        return jsonify({"message": "No fields to update"}), 400
        
    res = get_collection("users").update_one(
        {"_id": ObjectId(faculty_id), "role": "faculty"},
        {"$set": updates}
    )
    if res.matched_count == 0:
        return jsonify({"error": "Faculty not found"}), 404
    return jsonify({"message": "Faculty updated successfully"}), 200


# ─── Student Management ───────────────────────────────────────────────────────

@admin_bp.route("/students", methods=["GET"])
@token_required
@role_required("admin")
def list_students():
    users = get_collection("users")
    students = list(users.find({"role": "student"}, {"password": 0}))
    return jsonify([_serialize(s) for s in students]), 200


@admin_bp.route("/students", methods=["POST"])
@token_required
@role_required("admin")
def create_student():
    data = request.get_json(silent=True) or {}
    required = ["name", "email", "password", "reg_no", "department"]
    for field in required:
        if not data.get(field):
            return jsonify({"error": f"'{field}' is required"}), 400

    users = get_collection("users")
    if users.find_one({"email": data["email"].lower()}):
        return jsonify({"error": "Email already registered"}), 409

    doc = {
        "name": data["name"],
        "email": data["email"].strip().lower(),
        "password": hash_password(data["password"]),
        "reg_no": data["reg_no"],
        "department": data["department"],
        "role": "student",
        "created_at": datetime.utcnow(),
    }
    result = users.insert_one(doc)
    return jsonify({"message": "Student created", "id": str(result.inserted_id)}), 201

@admin_bp.route("/students/<student_id>", methods=["PUT"])
@token_required
@role_required("admin")
def update_student(student_id):
    data = request.get_json(silent=True) or {}
    updates = {}
    for field in ["name", "email", "reg_no", "department"]:
        if field in data:
            if field == "email":
                updates[field] = data[field].strip().lower()
            else:
                updates[field] = data[field]
                
    if not updates:
        return jsonify({"message": "No fields to update"}), 400
        
    res = get_collection("users").update_one(
        {"_id": ObjectId(student_id), "role": "student"},
        {"$set": updates}
    )
    if res.matched_count == 0:
        return jsonify({"error": "Student not found"}), 404
    return jsonify({"message": "Student updated successfully"}), 200

@admin_bp.route("/students/<student_id>", methods=["DELETE"])
@token_required
@role_required("admin")
def delete_student(student_id):
    sid_str = str(student_id)
    # CASCADE
    get_collection("submissions").delete_many({"student_id": sid_str})
    get_collection("results").delete_many({"student_id": sid_str})
    get_collection("revaluations").delete_many({"student_id": sid_str})
    
    res = get_collection("users").delete_one({"_id": ObjectId(student_id), "role": "student"})
    if res.deleted_count == 0:
        return jsonify({"error": "Student not found"}), 404
        
    return jsonify({"message": "Student and all related data deleted successfully"}), 200


# ─── Exam Management ─────────────────────────────────────────────────────────

@admin_bp.route("/exams", methods=["GET"])
@token_required
@role_required("admin")
def list_exams():
    exams = list(get_collection("exams").find())
    return jsonify([_serialize(e) for e in exams]), 200


@admin_bp.route("/exams", methods=["POST"])
@token_required
@role_required("admin")
def create_exam():
    data = request.get_json(silent=True) or {}
    required = ["title", "course_code", "department", "date", "assigned_faculty_id"]
    for field in required:
        if not data.get(field):
            return jsonify({"error": f"'{field}' is required"}), 400

    exams = get_collection("exams")
    doc = {
        "title": data["title"],
        "course_code": data["course_code"],
        "department": data["department"],
        "date": data["date"],
        "assigned_faculty_id": data["assigned_faculty_id"],
        "status": "pending",       # pending | evaluating | evaluated | published
        "created_at": datetime.utcnow(),
        "created_by": request.current_user.get("sub"),
    }
    result = exams.insert_one(doc)
    return jsonify({"message": "Exam created", "id": str(result.inserted_id)}), 201

@admin_bp.route("/exams/<exam_id>", methods=["PUT"])
@token_required
@role_required("admin")
def update_exam(exam_id):
    data = request.get_json(silent=True) or {}
    updates = {}
    for field in ["title", "course_code", "department", "date", "assigned_faculty_id"]:
        if field in data:
            updates[field] = data[field]
            
    if not updates:
        return jsonify({"message": "No fields to update"}), 400
        
    res = get_collection("exams").update_one({"_id": ObjectId(exam_id)}, {"$set": updates})
    if res.matched_count == 0:
        return jsonify({"error": "Exam not found"}), 404
        
    return jsonify({"message": "Exam updated successfully"}), 200

@admin_bp.route("/exams/<exam_id>", methods=["DELETE"])
@token_required
@role_required("admin")
def delete_exam(exam_id):
    xam_id_str = str(exam_id)
    # CASCADE
    get_collection("submissions").delete_many({"exam_id": xam_id_str})
    get_collection("results").delete_many({"exam_id": xam_id_str})
    get_collection("revaluations").delete_many({"exam_id": xam_id_str})
    
    exam_res = get_collection("exams").delete_one({"_id": ObjectId(exam_id)})
    if exam_res.deleted_count == 0:
        return jsonify({"error": "Exam not found"}), 404
        
    return jsonify({"message": "Exam and all related data deleted successfully"}), 200


@admin_bp.route("/exams/<exam_id>/results", methods=["GET"])
@token_required
@role_required("admin")
def exam_results(exam_id):
    """Fetch all evaluated results for a specific exam to preview before publishing."""
    results = list(get_collection("results").find({"exam_id": exam_id}))
    return jsonify([_serialize(r) for r in results]), 200


# ─── Publish Results ─────────────────────────────────────────────────────────

@admin_bp.route("/exams/<exam_id>/publish", methods=["POST"])
@token_required
@role_required("admin")
def publish_results(exam_id):
    results = get_collection("results")
    updated = results.update_many(
        {"exam_id": exam_id, "status": {"$in": ["evaluated", "verified"]}},
        {"$set": {"published": True, "published_at": datetime.utcnow()}}
    )
    get_collection("exams").update_one(
        {"_id": ObjectId(exam_id)},
        {"$set": {"status": "published"}}
    )
    return jsonify({"message": f"{updated.modified_count} results published"}), 200

@admin_bp.route("/exams/<exam_id>/revoke", methods=["POST"])
@token_required
@role_required("admin")
def revoke_results(exam_id):
    results = get_collection("results")
    updated = results.update_many(
        {"exam_id": exam_id, "published": True},
        {"$set": {"published": False, "published_at": None}}
    )
    get_collection("exams").update_one(
        {"_id": ObjectId(exam_id)},
        {"$set": {"status": "verified"}}
    )
    return jsonify({"message": f"{updated.modified_count} results revoked"}), 200

@admin_bp.route("/results/<result_id>/publish", methods=["POST"])
@token_required
@role_required("admin")
def publish_individual_result(result_id):
    results = get_collection("results")
    result = results.find_one({"_id": ObjectId(result_id)})
    if not result:
        return jsonify({"error": "Result not found"}), 404
        
    if result.get("status") not in ["evaluated", "verified"]:
        return jsonify({"error": "Cannot publish an unevaluated paper"}), 400
        
    results.update_one(
        {"_id": ObjectId(result_id)},
        {"$set": {"published": True, "published_at": datetime.utcnow()}}
    )
    get_collection("exams").update_one(
        {"_id": ObjectId(result["exam_id"])},
        {"$set": {"status": "published"}}
    )
    return jsonify({"message": "Result published successfully"}), 200

@admin_bp.route("/results/<result_id>/revoke", methods=["POST"])
@token_required
@role_required("admin")
def revoke_individual_result(result_id):
    results = get_collection("results")
    results.update_one(
        {"_id": ObjectId(result_id)},
        {"$set": {"published": False, "published_at": None}}
    )
    return jsonify({"message": "Result revoked successfully"}), 200

@admin_bp.route("/results/<result_id>", methods=["DELETE"])
@token_required
@role_required("admin")
def delete_result(result_id):
    result = get_collection("results").find_one({"_id": ObjectId(result_id)})
    if not result:
        return jsonify({"error": "Result not found"}), 404
        
    get_collection("submissions").update_one(
        {"_id": ObjectId(result["submission_id"])},
        {"$set": {"status": "pending", "evaluated_at": None}}
    )
    get_collection("revaluations").delete_many({"result_id": result_id})
    get_collection("results").delete_one({"_id": ObjectId(result_id)})
    
    return jsonify({"message": "Result deleted, submission reverted to pending"}), 200
