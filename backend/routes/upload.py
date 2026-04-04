from flask import Blueprint, request, jsonify
import os
import uuid
from datetime import datetime
from werkzeug.utils import secure_filename
from utils.db import get_collection
from utils.decorators import token_required, role_required
from config import Config

upload_bp = Blueprint("upload", __name__, url_prefix="/api/upload")
os.makedirs(Config.UPLOAD_FOLDER, exist_ok=True)


def _allowed(filename: str) -> bool:
    return "." in filename and filename.rsplit(".", 1)[1].lower() in Config.ALLOWED_EXTENSIONS


@upload_bp.route("/answer-sheet", methods=["POST"])
@token_required
@role_required("faculty", "admin")
def upload_answer_sheet():
    """Upload a student's scanned answer sheet."""
    if "file" not in request.files:
        return jsonify({"error": "No file provided"}), 400

    file = request.files["file"]
    if file.filename == "" or not _allowed(file.filename):
        return jsonify({"error": "Invalid file type. Allowed: png, jpg, jpeg, pdf"}), 400

    exam_id = request.form.get("exam_id")
    student_id = request.form.get("student_id")
    reg_no = request.form.get("reg_no", "")
    student_name = request.form.get("student_name", "")

    if not exam_id or not student_id:
        return jsonify({"error": "exam_id and student_id are required"}), 400

    # Save file with unique name
    ext = file.filename.rsplit(".", 1)[1].lower()
    filename = f"{uuid.uuid4().hex}.{ext}"
    save_path = os.path.join(Config.UPLOAD_FOLDER, filename)
    file.save(save_path)

    doc = {
        "exam_id": exam_id,
        "student_id": student_id,
        "reg_no": reg_no,
        "student_name": student_name,
        "file_path": save_path,
        "filename": secure_filename(file.filename),
        "status": "uploaded",  # uploaded | processing | evaluated | failed
        "uploaded_at": datetime.utcnow(),
        "uploaded_by": request.current_user["sub"],
    }
    result = get_collection("submissions").insert_one(doc)
    return jsonify({"message": "File uploaded", "submission_id": str(result.inserted_id)}), 201


@upload_bp.route("/question-paper", methods=["POST"])
@token_required
@role_required("admin")
def upload_question_paper():
    """Upload a question paper PDF for an exam."""
    if "file" not in request.files:
        return jsonify({"error": "No file provided"}), 400

    file = request.files["file"]
    if file.filename == "" or not _allowed(file.filename):
        return jsonify({"error": "Invalid file type"}), 400

    exam_id = request.form.get("exam_id")
    if not exam_id:
        return jsonify({"error": "exam_id is required"}), 400

    ext = file.filename.rsplit(".", 1)[1].lower()
    filename = f"qp_{exam_id}_{uuid.uuid4().hex[:8]}.{ext}"
    save_path = os.path.join(Config.UPLOAD_FOLDER, filename)
    file.save(save_path)

    get_collection("exams").update_one(
        {"_id": __import__("bson").ObjectId(exam_id)},
        {"$set": {"question_paper_path": save_path, "qp_uploaded_at": datetime.utcnow()}}
    )
    return jsonify({"message": "Question paper uploaded", "path": save_path}), 200
