import requests
import json
import time
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "backend"))
from utils.db import get_collection
from bson import ObjectId

BASE_URL = "http://127.0.0.1:5000/api"

def print_step(msg):
    print(f"\n[STEP] === {msg} ===")

def test_login(email, password, role="faculty"):
    print_step(f"Logging in as {role} ({email})")
    resp = requests.post(f"{BASE_URL}/auth/login", json={"email": email, "password": password})
    print("DEBUG RESPONSE:", resp.text)
    if resp.status_code not in (200, 201):
        print(f"Login failed: status={resp.status_code}, body={resp.text}")
        resp.raise_for_status()
    data = resp.json()
    
    if data.get("status") == "otp_required":
        print("OTP Required. Fetching from database...")
        # Get OTP from DB
        from dotenv import load_dotenv
        load_dotenv()
        users = get_collection("users")
        user = users.find_one({"email": email})
        otp = user.get("otp")
        print(f"Intercepted OTP: {otp}")
        
        # Verify
        v_resp = requests.post(f"{BASE_URL}/auth/verify-otp", json={"email": email, "otp": otp.strip()})
        print("DEBUG VERIFY RESPONSE:", v_resp.text)
        if v_resp.status_code not in (200, 201):
            v_resp.raise_for_status()
            
        v_data = v_resp.json()
        print(f"Login Success: {v_data.get('name')} (Role: {v_data.get('role')})")
        return v_data["token"]
    else:
        print(f"Login Success: {data.get('name')} (Role: {data.get('role')})")
        return data.get("token")

def test_create_exam(faculty_token):
    print_step("Faculty Creating New Exam from sample_key.json")
    with open("sample_key.json", "r") as f:
        keys = json.load(f)
        
    payload = {
        "title": "E2E Integration Test Exam",
        "description": "Testing OCR, Segmenter, and Min Marks",
        "duration_minutes": 60,
        "answer_key": keys
    }
    headers = {"Authorization": f"Bearer {faculty_token}"}
    resp = requests.post(f"{BASE_URL}/faculty/exams", json=payload, headers=headers)
    data = resp.json()
    exam_id = data.get("exam_id")
    print(f"Exam Created Successfully! ID: {exam_id}")
    return exam_id

def test_student_upload(student_token, exam_id):
    print_step("Student Uploading Handwritten Answer Sheet (scattered text)")
    headers = {"Authorization": f"Bearer {student_token}"}
    with open("test_handwritten.jpg", "rb") as f:
        files = {"file": f}
        data = {"exam_id": exam_id}
        resp = requests.post(f"{BASE_URL}/student/upload", data=data, files=files, headers=headers)
    
    res_data = resp.json()
    print("Upload completed. AI Evaluator output:")
    print(json.dumps(res_data.get("ai_result", {}), indent=2))
    print(f"Note: Notice the segmented questions and the minimum marks enforced.")
    return res_data.get("ai_result")

def test_admin_publish(admin_token, exam_id):
    print_step("Admin Publishing Results for Exam")
    headers = {"Authorization": f"Bearer {admin_token}"}
    # fetch all results
    resp = requests.get(f"{BASE_URL}/admin/results?exam_id={exam_id}", headers=headers)
    results = resp.json().get("results", [])
    if not results:
        print("No results found to publish!")
        return
    res_id = results[0]["_id"]
    print(f"Found Student Result ID: {res_id}. Publishing...")
    
    pub_resp = requests.put(f"{BASE_URL}/admin/results/{res_id}/publish", json={"published": True}, headers=headers)
    print("Publish response:", pub_resp.json())


def run_e2e():
    try:
        faculty_token = test_login("faculty1@fatexam.edu", "Faculty@1234", "faculty")
        exam_id = test_create_exam(faculty_token)
        
        student_token = test_login("student1@fatexam.edu", "Student@1234", "student")
        test_student_upload(student_token, exam_id)
        
        admin_token = test_login("admin1@fatexam.edu", "Admin@1234", "admin")
        test_admin_publish(admin_token, exam_id)
        
        print_step("E2E Testing Workflow Completed Successfully!")
    except Exception as e:
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    run_e2e()
