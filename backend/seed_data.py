"""
seed_data.py - Populate the database with realistic sample data.
Run from project root: venv\Scripts\python.exe backend\seed_data.py
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__)))

from utils.db import get_db
from datetime import datetime, timedelta
from bson import ObjectId

db = get_db()

# ── Fetch existing users ──────────────────────────────────────────────────────
users = db["users"]

faculty1 = users.find_one({"email": "faculty1@fatexam.edu"})
faculty2 = users.find_one({"email": "faculty2@fatexam.edu"})
faculty3 = users.find_one({"email": "faculty3@fatexam.edu"})
student1 = users.find_one({"email": "student1@fatexam.edu"})
student2 = users.find_one({"email": "student2@fatexam.edu"})
student3 = users.find_one({"email": "student3@fatexam.edu"})
admin1   = users.find_one({"email": "admin1@fatexam.edu"})

if not faculty1 or not student1:
    print("ERROR: Run seed_users.py first to create users!")
    sys.exit(1)

f1_id = str(faculty1["_id"])
f2_id = str(faculty2["_id"])
f3_id = str(faculty3["_id"])
s1_id = str(student1["_id"])
s2_id = str(student2["_id"])
s3_id = str(student3["_id"])
a1_id = str(admin1["_id"])

print("[SEED] Users loaded OK")

# ── Clear existing data ───────────────────────────────────────────────────────
db["exams"].delete_many({})
db["submissions"].delete_many({})
db["results"].delete_many({})
db["revaluations"].delete_many({})
print("[SEED] Old exam/submission/result data cleared")

# ── Create Exams ──────────────────────────────────────────────────────────────
answer_key_cs = [
    {"question_no": 1, "answer": "Object-Oriented Programming is a paradigm based on objects containing data and methods. Key concepts: encapsulation, inheritance, polymorphism, abstraction.", "marks": 10, "keywords": ["encapsulation", "inheritance", "polymorphism", "abstraction", "objects"]},
    {"question_no": 2, "answer": "Binary search works by repeatedly dividing the search interval in half. Time complexity O(log n). Requires sorted array.", "marks": 10, "keywords": ["binary search", "O(log n)", "sorted", "divide", "interval"]},
    {"question_no": 3, "answer": "SQL JOIN types: INNER JOIN returns matching rows from both tables. LEFT JOIN returns all rows from left table. RIGHT JOIN returns all rows from right table. FULL OUTER JOIN returns all rows when there is a match in either table.", "marks": 10, "keywords": ["INNER JOIN", "LEFT JOIN", "RIGHT JOIN", "FULL OUTER JOIN", "matching rows"]},
    {"question_no": 4, "answer": "TCP/IP protocol suite: Application layer, Transport layer (TCP/UDP), Internet layer (IP), Network Access layer. TCP provides reliable, ordered delivery. UDP is connectionless and faster.", "marks": 10, "keywords": ["TCP", "UDP", "IP", "layers", "reliable", "connectionless"]},
    {"question_no": 5, "answer": "Deadlock conditions: Mutual exclusion, Hold and wait, No preemption, Circular wait. Prevention: break any one of these conditions.", "marks": 10, "keywords": ["mutual exclusion", "hold and wait", "no preemption", "circular wait", "deadlock"]},
]

answer_key_math = [
    {"question_no": 1, "answer": "Differentiation of x^n = n*x^(n-1). Chain rule: d/dx[f(g(x))] = f'(g(x)) * g'(x). Product rule: d/dx[u*v] = u'v + uv'.", "marks": 10, "keywords": ["differentiation", "chain rule", "product rule", "derivative"]},
    {"question_no": 2, "answer": "Matrix multiplication: (AB)ij = sum of Aik * Bkj. Identity matrix: AI = IA = A. Determinant of 2x2 matrix: ad - bc.", "marks": 10, "keywords": ["matrix", "multiplication", "determinant", "identity matrix"]},
    {"question_no": 3, "answer": "Probability: P(A or B) = P(A) + P(B) - P(A and B). Bayes theorem: P(A|B) = P(B|A)*P(A)/P(B). Normal distribution bell curve.", "marks": 10, "keywords": ["probability", "Bayes theorem", "normal distribution", "P(A or B)"]},
]

now = datetime.utcnow()

exam1 = {
    "_id": ObjectId(),
    "title": "Data Structures & Algorithms - FAT",
    "course_code": "CS301",
    "department": "Computer Science",
    "date": (now - timedelta(days=10)).strftime("%Y-%m-%d"),
    "assigned_faculty_id": f1_id,
    "status": "published",
    "answer_key": answer_key_cs,
    "answer_key_uploaded_at": now - timedelta(days=12),
    "created_at": now - timedelta(days=15),
    "created_by": a1_id,
}

exam2 = {
    "_id": ObjectId(),
    "title": "Database Management Systems - FAT",
    "course_code": "CS302",
    "department": "Computer Science",
    "date": (now - timedelta(days=5)).strftime("%Y-%m-%d"),
    "assigned_faculty_id": f1_id,
    "status": "evaluated",
    "answer_key": answer_key_cs,
    "answer_key_uploaded_at": now - timedelta(days=7),
    "created_at": now - timedelta(days=8),
    "created_by": a1_id,
}

exam3 = {
    "_id": ObjectId(),
    "title": "Applied Mathematics - FAT",
    "course_code": "MA201",
    "department": "Mathematics",
    "date": (now - timedelta(days=3)).strftime("%Y-%m-%d"),
    "assigned_faculty_id": f2_id,
    "status": "pending",
    "answer_key": answer_key_math,
    "answer_key_uploaded_at": now - timedelta(days=4),
    "created_at": now - timedelta(days=6),
    "created_by": a1_id,
}

exam4 = {
    "_id": ObjectId(),
    "title": "Operating Systems - FAT",
    "course_code": "CS401",
    "department": "Computer Science",
    "date": (now + timedelta(days=5)).strftime("%Y-%m-%d"),
    "assigned_faculty_id": f3_id,
    "status": "pending",
    "created_at": now - timedelta(days=2),
    "created_by": a1_id,
}

db["exams"].insert_many([exam1, exam2, exam3, exam4])
print("[SEED] 4 exams created")

# ── Create Submissions ────────────────────────────────────────────────────────
sub1 = {
    "_id": ObjectId(),
    "exam_id": str(exam1["_id"]),
    "student_id": s1_id,
    "student_name": student1["name"],
    "reg_no": student1.get("reg_no", "21CSE001"),
    "file_path": "uploads/sample_answer_s1_e1.jpg",
    "status": "evaluated",
    "submitted_at": now - timedelta(days=9),
    "extracted_text": "Q1: OOP is a programming paradigm that uses objects. It supports encapsulation, inheritance and polymorphism. Q2: Binary search divides array in half each time, O(log n) complexity. Q3: INNER JOIN returns matching rows, LEFT JOIN keeps all left rows.",
}

sub2 = {
    "_id": ObjectId(),
    "exam_id": str(exam1["_id"]),
    "student_id": s2_id,
    "student_name": student2["name"],
    "reg_no": student2.get("reg_no", "21CSE002"),
    "file_path": "uploads/sample_answer_s2_e1.jpg",
    "status": "evaluated",
    "submitted_at": now - timedelta(days=9, hours=2),
    "extracted_text": "Q1: Object oriented programming uses classes and objects with encapsulation, polymorphism. Q2: Binary search O(log n) on sorted arrays. Q3: SQL JOIN types include INNER, LEFT, RIGHT, FULL OUTER JOIN.",
}

sub3 = {
    "_id": ObjectId(),
    "exam_id": str(exam1["_id"]),
    "student_id": s3_id,
    "student_name": student3["name"],
    "reg_no": student3.get("reg_no", "21IT003"),
    "file_path": "uploads/sample_answer_s3_e1.jpg",
    "status": "evaluated",
    "submitted_at": now - timedelta(days=9, hours=4),
    "extracted_text": "Q1: OOP paradigm. Q2: Binary search. Q3: SQL JOINs. Q4: TCP/IP. Q5: Deadlock.",
}

sub4 = {
    "_id": ObjectId(),
    "exam_id": str(exam2["_id"]),
    "student_id": s1_id,
    "student_name": student1["name"],
    "reg_no": student1.get("reg_no", "21CSE001"),
    "file_path": "uploads/sample_answer_s1_e2.jpg",
    "status": "evaluated",
    "submitted_at": now - timedelta(days=4),
    "extracted_text": "Q1: OOP concepts include encapsulation, inheritance, polymorphism and abstraction.",
}

sub5 = {
    "_id": ObjectId(),
    "exam_id": str(exam3["_id"]),
    "student_id": s1_id,
    "student_name": student1["name"],
    "reg_no": student1.get("reg_no", "21CSE001"),
    "file_path": "uploads/sample_answer_s1_e3.jpg",
    "status": "pending",
    "submitted_at": now - timedelta(days=2),
}

db["submissions"].insert_many([sub1, sub2, sub3, sub4, sub5])
print("[SEED] 5 submissions created")

# ── Create Results ─────────────────────────────────────────────────────────────
result1 = {
    "_id": ObjectId(),
    "exam_id": str(exam1["_id"]),
    "submission_id": str(sub1["_id"]),
    "student_id": s1_id,
    "student_name": student1["name"],
    "reg_no": student1.get("reg_no", "21CSE001"),
    "evaluation": [
        {"question_no": 1, "marks": 9, "max_marks": 10, "feedback": "Good understanding of OOP concepts. Mentioned encapsulation, inheritance and polymorphism.", "keywords_matched": ["encapsulation", "inheritance", "polymorphism"]},
        {"question_no": 2, "marks": 8, "max_marks": 10, "feedback": "Binary search explained well with O(log n) complexity.", "keywords_matched": ["binary search", "O(log n)", "sorted"]},
        {"question_no": 3, "marks": 7, "max_marks": 10, "feedback": "SQL JOINs partially explained. Missing FULL OUTER JOIN.", "keywords_matched": ["INNER JOIN", "LEFT JOIN"]},
        {"question_no": 4, "marks": 0, "max_marks": 10, "feedback": "Not attempted.", "keywords_matched": []},
        {"question_no": 5, "marks": 0, "max_marks": 10, "feedback": "Not attempted.", "keywords_matched": []},
    ],
    "total_marks": 24,
    "max_marks": 50,
    "percentage": 48.0,
    "status": "verified",
    "published": True,
    "evaluated_at": now - timedelta(days=8),
    "verified_by": f1_id,
    "verified_at": now - timedelta(days=7),
    "published_at": now - timedelta(days=6),
}

result2 = {
    "_id": ObjectId(),
    "exam_id": str(exam1["_id"]),
    "submission_id": str(sub2["_id"]),
    "student_id": s2_id,
    "student_name": student2["name"],
    "reg_no": student2.get("reg_no", "21CSE002"),
    "evaluation": [
        {"question_no": 1, "marks": 10, "max_marks": 10, "feedback": "Excellent answer covering all OOP pillars.", "keywords_matched": ["encapsulation", "inheritance", "polymorphism", "abstraction"]},
        {"question_no": 2, "marks": 9, "max_marks": 10, "feedback": "Binary search with complexity well explained.", "keywords_matched": ["binary search", "O(log n)", "sorted", "divide"]},
        {"question_no": 3, "marks": 10, "max_marks": 10, "feedback": "All JOIN types correctly described.", "keywords_matched": ["INNER JOIN", "LEFT JOIN", "RIGHT JOIN", "FULL OUTER JOIN"]},
        {"question_no": 4, "marks": 7, "max_marks": 10, "feedback": "TCP/IP layers described but missing some detail.", "keywords_matched": ["TCP", "UDP", "IP", "layers"]},
        {"question_no": 5, "marks": 6, "max_marks": 10, "feedback": "Deadlock conditions listed but prevention not discussed.", "keywords_matched": ["mutual exclusion", "circular wait"]},
    ],
    "total_marks": 42,
    "max_marks": 50,
    "percentage": 84.0,
    "status": "verified",
    "published": True,
    "evaluated_at": now - timedelta(days=8),
    "verified_by": f1_id,
    "verified_at": now - timedelta(days=7),
    "published_at": now - timedelta(days=6),
}

result3 = {
    "_id": ObjectId(),
    "exam_id": str(exam1["_id"]),
    "submission_id": str(sub3["_id"]),
    "student_id": s3_id,
    "student_name": student3["name"],
    "reg_no": student3.get("reg_no", "21IT003"),
    "evaluation": [
        {"question_no": 1, "marks": 4, "max_marks": 10, "feedback": "Very brief answer. Lacks explanation.", "keywords_matched": []},
        {"question_no": 2, "marks": 3, "max_marks": 10, "feedback": "Incomplete. No complexity analysis.", "keywords_matched": []},
        {"question_no": 3, "marks": 3, "max_marks": 10, "feedback": "Not explained in detail.", "keywords_matched": []},
        {"question_no": 4, "marks": 4, "max_marks": 10, "feedback": "Brief mention only.", "keywords_matched": ["TCP", "IP"]},
        {"question_no": 5, "marks": 4, "max_marks": 10, "feedback": "Mentioned deadlock but no conditions.", "keywords_matched": []},
    ],
    "total_marks": 18,
    "max_marks": 50,
    "percentage": 36.0,
    "status": "verified",
    "published": True,
    "evaluated_at": now - timedelta(days=8),
    "verified_by": f1_id,
    "verified_at": now - timedelta(days=7),
    "published_at": now - timedelta(days=6),
}

result4 = {
    "_id": ObjectId(),
    "exam_id": str(exam2["_id"]),
    "submission_id": str(sub4["_id"]),
    "student_id": s1_id,
    "student_name": student1["name"],
    "reg_no": student1.get("reg_no", "21CSE001"),
    "evaluation": [
        {"question_no": 1, "marks": 8, "max_marks": 10, "feedback": "Good OOP explanation.", "keywords_matched": ["encapsulation", "inheritance", "polymorphism"]},
    ],
    "total_marks": 8,
    "max_marks": 10,
    "percentage": 80.0,
    "status": "evaluated",
    "published": False,
    "evaluated_at": now - timedelta(days=3),
}

db["results"].insert_many([result1, result2, result3, result4])
print("[SEED] 4 results created")

# ── Create Revaluation ─────────────────────────────────────────────────────────
reval1 = {
    "_id": ObjectId(),
    "result_id": str(result1["_id"]),
    "exam_id": str(exam1["_id"]),
    "student_id": s1_id,
    "student_name": student1["name"],
    "reason": "I believe my answer for Question 3 was more detailed than marked. I covered all JOIN types including FULL OUTER JOIN in my answer sheet.",
    "status": "pending",
    "requested_at": now - timedelta(days=5),
}

db["revaluations"].insert_one(reval1)
print("[SEED] 1 revaluation request created")

print("\n[SEED] Done! Summary:")
print("  - 4 Exams (2 published, 1 evaluated, 1 pending)")
print("  - 5 Submissions")
print("  - 4 Results (3 published, 1 evaluated)")
print("  - 1 Revaluation request")
print("\nYour dashboards should now show real data!")
