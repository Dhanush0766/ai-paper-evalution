"""
seed.py — Bootstrap the database with an initial Admin user.
Run this once after setting up your MongoDB connection.

Usage:
    cd backend
    python seed.py
"""
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from utils.db import get_db
from utils.auth_utils import hash_password
from datetime import datetime

def seed():
    db = get_db()
    users = db["users"]

    # ── Sample Data Set ──────────────────────────────────────────────────────────
    sample_users = [
        # Admins
        {"email": "admin1@fatexam.edu", "password": "Admin@1234", "name": "Principal Admin", "role": "admin", "department": "Administration"},
        {"email": "admin2@fatexam.edu", "password": "Admin@5678", "name": "Exam Committee Admin", "role": "admin", "department": "Examination Cell"},
        
        # Faculty
        {"email": "faculty1@fatexam.edu", "password": "Faculty@1234", "name": "Dr. Alan Turing", "role": "faculty", "department": "Computer Science"},
        {"email": "faculty2@fatexam.edu", "password": "Faculty@5678", "name": "Prof. Ada Lovelace", "role": "faculty", "department": "Mathematics"},
        {"email": "faculty3@fatexam.edu", "password": "Faculty@9012", "name": "Dr. Grace Hopper", "role": "faculty", "department": "Information Tech"},
        
        # Students
        {"email": "student1@fatexam.edu", "password": "Student@1234", "name": "Alice Smith", "role": "student", "reg_no": "21CSE001", "department": "Computer Science"},
        {"email": "student2@fatexam.edu", "password": "Student@5678", "name": "Bob Johnson", "role": "student", "reg_no": "21CSE002", "department": "Computer Science"},
        {"email": "student3@fatexam.edu", "password": "Student@9012", "name": "Charlie Davis", "role": "student", "reg_no": "21IT003", "department": "Information Tech"},
    ]

    for user in sample_users:
        if users.find_one({"email": user["email"]}):
            print(f"[SEED] User already exists: {user['email']}")
        else:
            hashed_pwd = hash_password(user["password"])
            db_user = {**user, "password": hashed_pwd, "created_at": datetime.utcnow()}
            users.insert_one(db_user)
            print(f"[SEED] ✅ {user['role'].capitalize()} created — email: {user['email']} | password: {user['password']}")

    print("\n[SEED] ─── MongoDB Indexes ───────────────────────────────────────────")
    # Unique email index
    users.create_index("email", unique=True)
    db["exams"].create_index("assigned_faculty_id")
    db["submissions"].create_index([("exam_id", 1), ("student_id", 1)])
    db["results"].create_index([("student_id", 1), ("published", 1)])
    db["revaluations"].create_index("student_id")
    print("[SEED] ✅ Indexes created")
    print("\n[SEED] Database seeded successfully. You can now run the app.")

if __name__ == "__main__":
    seed()
