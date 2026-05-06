import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from utils.db import get_db
from utils.auth_utils import hash_password
from datetime import datetime

db = get_db()
users = db['users']

sample_users = [
    {'email': 'admin1@fatexam.edu', 'password': 'Admin@1234', 'name': 'Principal Admin', 'role': 'admin', 'department': 'Administration'},
    {'email': 'admin2@fatexam.edu', 'password': 'Admin@5678', 'name': 'Exam Committee Admin', 'role': 'admin', 'department': 'Examination Cell'},
    {'email': 'faculty1@fatexam.edu', 'password': 'Faculty@1234', 'name': 'Dr. Alan Turing', 'role': 'faculty', 'department': 'Computer Science'},
    {'email': 'faculty2@fatexam.edu', 'password': 'Faculty@5678', 'name': 'Prof. Ada Lovelace', 'role': 'faculty', 'department': 'Mathematics'},
    {'email': 'faculty3@fatexam.edu', 'password': 'Faculty@9012', 'name': 'Dr. Grace Hopper', 'role': 'faculty', 'department': 'Information Tech'},
    {'email': 'student1@fatexam.edu', 'password': 'Student@1234', 'name': 'Alice Smith', 'role': 'student', 'reg_no': '21CSE001', 'department': 'Computer Science'},
    {'email': 'student2@fatexam.edu', 'password': 'Student@5678', 'name': 'Bob Johnson', 'role': 'student', 'reg_no': '21CSE002', 'department': 'Computer Science'},
    {'email': 'student3@fatexam.edu', 'password': 'Student@9012', 'name': 'Charlie Davis', 'role': 'student', 'reg_no': '21IT003', 'department': 'Information Tech'},
]

for u in sample_users:
    if users.find_one({'email': u['email']}):
        print('EXISTS:', u['email'])
    else:
        hashed = hash_password(u['password'])
        users.insert_one({**u, 'password': hashed, 'created_at': datetime.utcnow()})
        print('CREATED:', u['role'].upper(), '-', u['email'], '|', u['password'])

users.create_index('email', unique=True)
db['exams'].create_index('assigned_faculty_id')
db['submissions'].create_index([('exam_id', 1), ('student_id', 1)])
print('DONE - All users ready!')
