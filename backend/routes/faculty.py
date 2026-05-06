from flask import Blueprint, request, jsonify
from bson import ObjectId
from datetime import datetime
import os
from utils.db import get_collection
from utils.decorators import token_required, role_required

faculty_bp = Blueprint("faculty", __name__, url_prefix="/api/faculty")


def _serialize(doc):
    doc["_id"] = str(doc["_id"])
    return doc


# ─── Assigned Exams ───────────────────────────────────────────────────────────

@faculty_bp.route("/exams", methods=["GET"])
@token_required
@role_required("faculty")
def my_exams():
    faculty_id = request.current_user["sub"]
    exams = list(get_collection("exams").find({"assigned_faculty_id": faculty_id}))
    return jsonify([_serialize(e) for e in exams]), 200


# ─── Submissions for an Exam ─────────────────────────────────────────────────

@faculty_bp.route("/exams/<exam_id>/submissions", methods=["GET"])
@token_required
@role_required("faculty")
def exam_submissions(exam_id):
    subs = list(get_collection("submissions").find({"exam_id": exam_id}))
    return jsonify([_serialize(s) for s in subs]), 200


# ─── Trigger Evaluation ───────────────────────────────────────────────────────

@faculty_bp.route("/submissions/<sub_id>/evaluate", methods=["POST"])
@token_required
@role_required("faculty")
def trigger_evaluation(sub_id):
    from services.ocr_engine import extract_text
    from services.segmenter import segment_answers
    from services.ai_evaluator import evaluate_submission

    subs = get_collection("submissions")
    sub = subs.find_one({"_id": ObjectId(sub_id)})
    if not sub:
        return jsonify({"error": "Submission not found"}), 404

    # Fetch answer key for the exam
    exams = get_collection("exams")
    exam = exams.find_one({"_id": ObjectId(sub["exam_id"])})
    if not exam or not exam.get("answer_key"):
        return jsonify({"error": "Answer key not uploaded for this exam"}), 400

    # Update status to processing
    subs.update_one({"_id": ObjectId(sub_id)}, {"$set": {"status": "processing"}})

    try:
        # Step 1: OCR — use stored extracted_text if available, else run OCR
        raw_text = sub.get("extracted_text", "")
        if not raw_text:
            file_path = sub["file_path"]
            if not os.path.isabs(file_path):
                backend_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
                file_path = os.path.join(backend_dir, file_path)
            raw_text = extract_text(file_path)

        # Step 2: Segment
        student_answers = segment_answers(raw_text)

        # Step 3: AI Evaluate
        evaluation = evaluate_submission(student_answers, exam["answer_key"])

        # Step 4: Store result
        result_doc = {
            "exam_id": sub["exam_id"],
            "submission_id": sub_id,
            "student_id": sub["student_id"],
            "student_name": sub.get("student_name", ""),
            "reg_no": sub.get("reg_no", ""),
            "evaluation": evaluation["questions"],
            "total_marks": evaluation["total_marks"],
            "max_marks": evaluation["max_marks"],
            "percentage": evaluation["percentage"],
            "status": "evaluated",
            "published": False,
            "evaluated_at": datetime.utcnow(),
        }
        get_collection("results").insert_one(result_doc)
        subs.update_one({"_id": ObjectId(sub_id)}, {"$set": {
            "status": "evaluated",
            "extracted_text": raw_text,
        }})

        return jsonify({"message": "Evaluation complete", "result": {
            "total_marks": evaluation["total_marks"],
            "max_marks": evaluation["max_marks"],
            "percentage": evaluation["percentage"],
        }}), 200

    except Exception as e:
        subs.update_one({"_id": ObjectId(sub_id)}, {"$set": {"status": "failed"}})
        return jsonify({"error": str(e)}), 500


# ─── View & Verify Results ────────────────────────────────────────────────────

@faculty_bp.route("/exams/<exam_id>/results", methods=["GET"])
@token_required
@role_required("faculty")
def exam_results(exam_id):
    """Fetch all evaluated results for a specific exam."""
    results = list(get_collection("results").find({"exam_id": exam_id}))
    return jsonify([_serialize(r) for r in results]), 200

@faculty_bp.route("/results/<result_id>", methods=["GET"])
@token_required
@role_required("faculty")
def get_result(result_id):
    result = get_collection("results").find_one({"_id": ObjectId(result_id)})
    if not result:
        return jsonify({"error": "Result not found"}), 404
    return jsonify(_serialize(result)), 200


@faculty_bp.route("/results/<result_id>/verify", methods=["POST"])
@token_required
@role_required("faculty")
def verify_result(result_id):
    """Faculty approves or overrides AI marks."""
    data = request.get_json(silent=True) or {}
    overrides = data.get("overrides", {})  # {q_no: new_marks}
    results = get_collection("results")
    result = results.find_one({"_id": ObjectId(result_id)})
    if not result:
        return jsonify({"error": "Result not found"}), 404

    questions = result.get("evaluation", [])
    total = 0
    for q in questions:
        if str(q["question_no"]) in overrides:
            q["marks"] = overrides[str(q["question_no"])]
            q["manually_overridden"] = True
        total += q.get("marks", 0)

    results.update_one({"_id": ObjectId(result_id)}, {"$set": {
        "evaluation": questions,
        "total_marks": total,
        "percentage": round((total / result["max_marks"]) * 100, 2) if result["max_marks"] else 0,
        "status": "verified",
        "verified_by": request.current_user["sub"],
        "verified_at": datetime.utcnow(),
    }})
    
    if result.get("revaluation_status") == "pending":
        get_collection("revaluations").update_many(
            {"result_id": result_id, "status": "pending"},
            {"$set": {"status": "completed"}}
        )
        results.update_one({"_id": ObjectId(result_id)}, {"$set": {"revaluation_status": "completed"}})

    return jsonify({"message": "Result verified", "total_marks": total}), 200

@faculty_bp.route("/revaluations", methods=["GET"])
@token_required
@role_required("faculty")
def get_revaluations():
    faculty_id = request.current_user["sub"]
    my_exams = list(get_collection("exams").find({"assigned_faculty_id": faculty_id}))
    exam_ids = [str(e["_id"]) for e in my_exams]
    
    revals = list(get_collection("revaluations").find({
        "exam_id": {"$in": exam_ids},
        "status": "pending"
    }))
    
    return jsonify([_serialize(r) for r in revals]), 200


# ─── Upload Answer Key ────────────────────────────────────────────────────────

@faculty_bp.route("/exams/<exam_id>/answer-key", methods=["POST"])
@token_required
@role_required("faculty", "admin")
def upload_answer_key(exam_id):
    """Upload structured answer key as JSON."""
    data = request.get_json(silent=True) or {}
    answer_key = data.get("answer_key")  # list of {question_no, answer, marks, keywords}
    if not answer_key:
        return jsonify({"error": "answer_key is required"}), 400

    get_collection("exams").update_one(
        {"_id": ObjectId(exam_id)},
        {"$set": {"answer_key": answer_key, "answer_key_uploaded_at": datetime.utcnow()}}
    )
    return jsonify({"message": "Answer key uploaded"}), 200

@faculty_bp.route("/parse-answer-key-doc", methods=["POST"])
@token_required
@role_required("faculty", "admin")
def parse_answer_key_doc():
    """Upload an image/pdf of an answer key and run OCR + structured JSON parsing."""
    import os
    import time
    from werkzeug.utils import secure_filename
    from services.ocr_engine import extract_text
    from services.key_parser import parse_answer_key_text

    if "file" not in request.files:
        return jsonify({"error": "No file part"}), 400
    
    f = request.files["file"]
    if f.filename == "":
        return jsonify({"error": "No selected file"}), 400
        
    os.makedirs("uploads/keys", exist_ok=True)
    filepath = os.path.join("uploads/keys", f"{int(time.time())}_{secure_filename(f.filename)}")
    f.save(filepath)

    try:
        raw_text = extract_text(filepath)
        structured_json = parse_answer_key_text(raw_text)
        return jsonify({"message": "Successfully parsed document", "parsed_json": structured_json, "raw_text": raw_text}), 200
    except Exception as e:
        return jsonify({"error": f"Failed to parse document: {str(e)}"}), 500

@faculty_bp.route("/results/<result_id>", methods=["DELETE"])
@token_required
@role_required("faculty")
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
    
    return jsonify({"message": "Result deleted successfully"}), 200

