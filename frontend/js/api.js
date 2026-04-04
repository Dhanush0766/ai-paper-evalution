/**
 * api.js — Central API client for the FAT Exam Correction System.
 * All backend calls go through this module.
 */

const API_BASE = "http://localhost:5000/api";

// ─── Token Management ─────────────────────────────────────────────────────────

const Auth = {
  setToken: (token) => localStorage.setItem("fat_token", token),
  getToken: () => localStorage.getItem("fat_token"),
  setRole:  (role) => localStorage.setItem("fat_role", role),
  getRole:  () => localStorage.getItem("fat_role"),
  setName:  (name) => localStorage.setItem("fat_name", name),
  getName:  () => localStorage.getItem("fat_name"),
  setEmail: (email) => localStorage.setItem("fat_email", email),
  getEmail: () => localStorage.getItem("fat_email"),
  clear: () => {
    localStorage.removeItem("fat_token");
    localStorage.removeItem("fat_role");
    localStorage.removeItem("fat_name");
    localStorage.removeItem("fat_email");
  },
  isLoggedIn: () => !!localStorage.getItem("fat_token"),
};


// ─── Core Fetch Wrapper ───────────────────────────────────────────────────────

async function request(method, path, body = null, isFormData = false) {
  const headers = {};
  const token = Auth.getToken();
  if (token) headers["Authorization"] = `Bearer ${token}`;
  if (!isFormData) headers["Content-Type"] = "application/json";

  const opts = { method, headers };
  if (body) opts.body = isFormData ? body : JSON.stringify(body);

  const res = await fetch(`${API_BASE}${path}`, opts);
  const data = await res.json().catch(() => ({}));

  if (!res.ok) throw { status: res.status, message: data.error || "Request failed" };
  return data;
}

// Convenience methods
const get  = (path)        => request("GET",    path);
const post = (path, body)  => request("POST",   path, body);
const put  = (path, body)  => request("PUT",    path, body);
const del  = (path)        => request("DELETE", path);
const upload = (path, fd)  => request("POST",   path, fd, true);


// ─── Auth API ─────────────────────────────────────────────────────────────────

const authAPI = {
  login:     (email, password) => post("/auth/login", { email, password }),
  register:  (data)            => post("/auth/register", data),
  verifyOtp: (email, otp)      => post("/auth/verify-otp", { email, otp }),
  resendOtp: (email)           => post("/auth/resend-otp", { email }),
  me:        ()                => get("/auth/me"),
};


// ─── Admin API ────────────────────────────────────────────────────────────────

const adminAPI = {
  stats:          ()             => get("/admin/stats"),
  listFaculty:    ()             => get("/admin/faculty"),
  createFaculty:  (data)         => post("/admin/faculty", data),
  updateFaculty:  (id, data)     => put(`/admin/faculty/${id}`, data),
  deleteFaculty:  (id)           => del(`/admin/faculty/${id}`),
  listStudents:   ()             => get("/admin/students"),
  createStudent:  (data)         => post("/admin/students", data),
  updateStudent:  (id, data)     => put(`/admin/students/${id}`, data),
  deleteStudent:  (id)           => del(`/admin/students/${id}`),
  listExams:      ()             => get("/admin/exams"),
  createExam:     (data)         => post("/admin/exams", data),
  updateExam:     (id, data)     => put(`/admin/exams/${id}`, data),
  deleteExam:     (id)           => del(`/admin/exams/${id}`),
  examResults:    (examId)       => get(`/admin/exams/${examId}/results`),
  publishResults: (examId)       => post(`/admin/exams/${examId}/publish`, {}),
  revokeResults:  (examId)       => post(`/admin/exams/${examId}/revoke`, {}),
  publishIndividualResult: (resultId) => post(`/admin/results/${resultId}/publish`, {}),
  revokeIndividualResult:  (resultId) => post(`/admin/results/${resultId}/revoke`, {}),
  deleteResult:   (resultId)     => del(`/admin/results/${resultId}`),
};


// ─── Faculty API ──────────────────────────────────────────────────────────────

const facultyAPI = {
  myExams:        ()            => get("/faculty/exams"),
  submissions:    (examId)      => get(`/faculty/exams/${examId}/submissions`),
  evaluate:       (subId)       => post(`/faculty/submissions/${subId}/evaluate`, {}),
  examResults:    (examId)      => get(`/faculty/exams/${examId}/results`),
  getResult:      (resultId)    => get(`/faculty/results/${resultId}`),
  verifyResult:   (resultId, overrides) => post(`/faculty/results/${resultId}/verify`, { overrides }),
  uploadAnswerKey:(examId, key) => post(`/faculty/exams/${examId}/answer-key`, { answer_key: key }),
  parseAnswerKeyDoc: (formData) => upload("/faculty/parse-answer-key-doc", formData),
  deleteResult:   (resultId)    => del(`/faculty/results/${resultId}`),
  getRevaluations:()            => get("/faculty/revaluations"),
};


// ─── Student API ──────────────────────────────────────────────────────────────

const studentAPI = {
  myResults:     ()            => get("/student/results"),
  resultDetail:  (id)          => get(`/student/results/${id}`),
  applyReval:    (id, reason)  => post(`/student/results/${id}/revaluation`, { reason }),
  myRevals:      ()            => get("/student/revaluations"),
  profile:       ()            => get("/student/profile"),
};


// ─── Upload API ───────────────────────────────────────────────────────────────

const uploadAPI = {
  answerSheet: (formData) => upload("/upload/answer-sheet", formData),
  questionPaper: (formData) => upload("/upload/question-paper", formData),
};


// ─── Route Guard ─────────────────────────────────────────────────────────────

function guardRoute(expectedRole) {
  if (!Auth.isLoggedIn()) {
    window.location.href = "/index.html";
    return false;
  }
  const role = Auth.getRole();
  if (expectedRole && role !== expectedRole) {
    redirectByRole(role);
    return false;
  }
  return true;
}

function redirectByRole(role) {
  role = role || Auth.getRole();
  if (role === "admin")   window.location.href = "/pages/admin-dashboard.html";
  else if (role === "faculty") window.location.href = "/pages/faculty-dashboard.html";
  else                   window.location.href = "/pages/student-dashboard.html";
}

// Make modules available as globals (no bundler)
window.Auth = Auth;
window.authAPI = authAPI;
window.adminAPI = adminAPI;
window.facultyAPI = facultyAPI;
window.studentAPI = studentAPI;
window.uploadAPI = uploadAPI;
window.guardRoute = guardRoute;
window.redirectByRole = redirectByRole;
