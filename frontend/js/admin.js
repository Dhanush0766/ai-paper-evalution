/**
 * admin.js — Admin dashboard logic.
 */

// ─── Init ─────────────────────────────────────────────────────────────────────
window.addEventListener("DOMContentLoaded", () => {
  if (!window.guardRoute("admin")) return;
  const name = window.Auth.getName() || "Admin";
  document.getElementById("admin-name").textContent = name;
  document.getElementById("admin-avatar").textContent = name.charAt(0).toUpperCase();
  loadStats();
  loadFaculty();
  loadExams();
  loadStudents();
});

// ─── Navigation ───────────────────────────────────────────────────────────────
const sections = ["overview", "exams", "faculty", "students", "publish"];
const titles = {
  overview: ["Dashboard", "System overview and quick stats"],
  exams:    ["Exams", "Manage all examinations"],
  faculty:  ["Faculty", "Manage faculty members"],
  students: ["Students", "Manage enrolled students"],
  publish:  ["Publish Results", "Publish verified results to students"],
};

window.showSection = function(id) {
  sections.forEach(s => {
    const sec = document.getElementById(`sec-${s}`);
    const nav = document.getElementById(`nav-${s}`);
    if (sec) sec.style.display = s === id ? "" : "none";
    if (nav) nav.classList.toggle("active", s === id);
  });
  const [title, sub] = titles[id] || ["", ""];
  document.getElementById("section-title").textContent = title;
  document.getElementById("section-sub").textContent = sub;
  if (id === "publish") loadPublishList();
};

// ─── Modal ────────────────────────────────────────────────────────────────────
window.openModal  = id => document.getElementById(id).classList.add("open");
window.closeModal = id => document.getElementById(id).classList.remove("open");
document.querySelectorAll(".modal-overlay").forEach(overlay =>
  overlay.addEventListener("click", e => { if (e.target === overlay) overlay.classList.remove("open"); })
);

// ─── Logout ───────────────────────────────────────────────────────────────────
window.logout = function() {
  window.Auth.clear();
  window.location.href = "../index.html";
};

// ─── Stats ────────────────────────────────────────────────────────────────────
async function loadStats() {
  try {
    const s = await window.adminAPI.stats();
    const grid = document.getElementById("stats-grid");
    grid.innerHTML = `
      ${statCard("📋", "Exams",      s.total_exams,       "purple")}
      ${statCard("👨‍🏫", "Faculty",    s.total_faculty,     "teal")}
      ${statCard("👨‍🎓", "Students",   s.total_students,    "yellow")}
      ${statCard("✅", "Evaluated",  s.evaluated,         "green")}
    `;
  } catch (e) {
    console.error("Stats error", e);
  }
}

function statCard(icon, label, val, color) {
  return `<div class="stat-card">
    <div class="stat-icon ${color}">${icon}</div>
    <div><div class="stat-value">${val ?? 0}</div><div class="stat-label">${label}</div></div>
  </div>`;
}

// ─── Exams ────────────────────────────────────────────────────────────────────
let _exams = [];
let _faculty = [];

async function loadExams() {
  try {
    _exams = await window.adminAPI.listExams();
    renderExamTable();
    renderRecentExams();
    populateFacultyDropdown();
  } catch (e) { console.error("Exams error", e); }
}

function statusBadge(status) {
  const map = {
    pending:    "muted",
    evaluating: "warning",
    evaluated:  "primary",
    published:  "success",
    verified:   "accent",
  };
  return `<span class="badge badge-${map[status] || "muted"}">${status}</span>`;
}

function renderExamTable() {
  const tbody = document.getElementById("exams-tbody");
  if (!_exams.length) {
    tbody.innerHTML = `<tr><td colspan="6" style="text-align:center;color:var(--text-muted)">No exams created yet</td></tr>`;
    return;
  }
  tbody.innerHTML = _exams.map(e => `
    <tr>
      <td><strong>${e.title}</strong></td>
      <td><span class="badge badge-muted">${e.course_code}</span></td>
      <td>${e.department}</td>
      <td>${e.date || "—"}</td>
      <td>${statusBadge(e.status)}</td>
      <td>
        <div class="flex flex-gap-sm" style="flex-wrap: nowrap">
          <button class="btn btn-outline btn-sm" onclick="showSection('publish')">🚀 Publish</button>
          <button class="btn btn-primary btn-sm" onclick="openEditExam('${e._id}')">✏️ Edit</button>
          <button class="btn btn-danger btn-sm" onclick="deleteExam('${e._id}')">🗑️ Del</button>
        </div>
      </td>
    </tr>
  `).join("");
}

window.openCreateExam = function() {
  document.getElementById("exam-id").value = "";
  document.getElementById("exam-form").reset();
  document.getElementById("exam-modal-title").textContent = "Create New Exam";
  openModal('exam-modal');
};

window.openEditExam = function(id) {
  const e = _exams.find(x => x._id === id);
  if (!e) return;
  document.getElementById("exam-id").value = e._id;
  document.getElementById("exam-title").value = e.title;
  document.getElementById("exam-course").value = e.course_code;
  document.getElementById("exam-dept").value = e.department;
  document.getElementById("exam-date").value = e.date || "";
  document.getElementById("exam-faculty").value = e.assigned_faculty_id || "";
  document.getElementById("exam-modal-title").textContent = "Edit Exam";
  openModal('exam-modal');
};

window.deleteExam = async function(id) {
  if (!confirm("Delete this Exam permanently? This action will DESTROY all associated submissions, results, and revaluations instantly. Proceed?")) return;
  try {
    await window.adminAPI.deleteExam(id);
    loadExams(); loadStats();
  } catch(e) { alert("Error: " + e.message); }
};

function renderRecentExams() {
  const list = document.getElementById("recent-exams-list");
  const recent = _exams.slice(-5).reverse();
  if (!recent.length) { list.innerHTML = "<p>No exams yet.</p>"; return; }
  list.innerHTML = recent.map(e => `
    <div class="flex-between" style="padding:8px 0;border-bottom:1px solid var(--border-color)">
      <span style="font-size:0.875rem;font-weight:500">${e.title}</span>
      ${statusBadge(e.status)}
    </div>
  `).join("");
}

// Create exam
document.getElementById("exam-form")?.addEventListener("submit", async e => {
  e.preventDefault();
  const err = document.getElementById("exam-form-error");
  err.style.display = "none";
  try {
    const id = document.getElementById("exam-id").value;
    const pay = {
      title: document.getElementById("exam-title").value,
      course_code: document.getElementById("exam-course").value,
      department: document.getElementById("exam-dept").value,
      date: document.getElementById("exam-date").value,
      assigned_faculty_id: document.getElementById("exam-faculty").value,
    };
    if (id) await window.adminAPI.updateExam(id, pay);
    else await window.adminAPI.createExam(pay);
    
    closeModal("exam-modal");
    loadExams();
    loadStats();
  } catch (ex) {
    err.textContent = ex.message; err.style.display = "flex";
  }
});

function populateFacultyDropdown() {
  const sel = document.getElementById("exam-faculty");
  if (!sel) return;
  sel.innerHTML = `<option value="">Select Faculty...</option>` +
    _faculty.map(f => `<option value="${f._id}">${f.name} — ${f.department}</option>`).join("");
}

// ─── Faculty ─────────────────────────────────────────────────────────────────
async function loadFaculty() {
  try {
    _faculty = await window.adminAPI.listFaculty();
    renderFacultyTable();
    populateFacultyDropdown();
  } catch (e) { console.error("Faculty error", e); }
}

function renderFacultyTable() {
  const tbody = document.getElementById("faculty-tbody");
  if (!_faculty.length) {
    tbody.innerHTML = `<tr><td colspan="4" style="text-align:center;color:var(--text-muted)">No faculty added yet</td></tr>`;
    return;
  }
  tbody.innerHTML = _faculty.map(f => `
    <tr>
      <td><strong>${f.name}</strong></td>
      <td>${f.email}</td>
      <td>${f.department}</td>
      <td class="flex flex-gap-sm">
        <button class="btn btn-outline btn-sm" onclick="openEditFaculty('${f._id}')">✏️ Edit</button>
        <button class="btn btn-danger btn-sm" onclick="deleteFaculty('${f._id}','${f.name}')">🗑️ Remove</button>
      </td>
    </tr>
  `).join("");
}

window.openCreateFaculty = function() {
  document.getElementById("fac-id").value = "";
  document.getElementById("faculty-form").reset();
  document.getElementById("fac-pw").required = true;
  document.getElementById("fac-pw").placeholder = "Min 8 characters";
  document.getElementById("fac-modal-title").textContent = "Add Faculty Member";
  openModal('faculty-modal');
};

window.openEditFaculty = function(id) {
  const f = _faculty.find(x => x._id === id);
  if (!f) return;
  document.getElementById("fac-id").value = f._id;
  document.getElementById("fac-name").value = f.name;
  document.getElementById("fac-email").value = f.email;
  document.getElementById("fac-dept").value = f.department;
  document.getElementById("fac-pw").required = false;
  document.getElementById("fac-pw").placeholder = "Leave blank to keep current password";
  document.getElementById("fac-modal-title").textContent = "Edit Faculty Member";
  openModal('faculty-modal');
};

document.getElementById("faculty-form")?.addEventListener("submit", async e => {
  e.preventDefault();
  const err = document.getElementById("fac-form-error");
  err.style.display = "none";
  try {
    const id = document.getElementById("fac-id").value;
    const pay = {
      name: document.getElementById("fac-name").value,
      email: document.getElementById("fac-email").value,
      department: document.getElementById("fac-dept").value,
    };
    const p = document.getElementById("fac-pw").value;
    if (p) pay.password = p; // Send password only if explicitly provided

    if (id) await window.adminAPI.updateFaculty(id, pay);
    else await window.adminAPI.createFaculty(pay);
    
    closeModal("faculty-modal");
    loadFaculty();
    loadStats();
    e.target.reset();
  } catch (ex) { err.textContent = ex.message; err.style.display = "flex"; }
});

window.deleteFaculty = async function(id, name) {
  if (!confirm(`Remove faculty "${name}"?`)) return;
  try {
    await window.adminAPI.deleteFaculty(id);
    loadFaculty(); loadStats();
  } catch (ex) { alert(ex.message); }
};

// ─── Students ─────────────────────────────────────────────────────────────────
let _students = [];
async function loadStudents() {
  try {
    _students = await window.adminAPI.listStudents();
    renderStudentTable();
  } catch (e) { console.error("Students error", e); }
}

function renderStudentTable() {
  const tbody = document.getElementById("students-tbody");
  if (!_students.length) {
    tbody.innerHTML = `<tr><td colspan="5" style="text-align:center;color:var(--text-muted)">No students added yet</td></tr>`;
    return;
  }
  tbody.innerHTML = _students.map(s => `
    <tr>
      <td><strong>${s.name}</strong></td>
      <td>${s.email}</td>
      <td><span class="badge badge-muted">${s.reg_no}</span></td>
      <td>${s.department}</td>
      <td class="flex flex-gap-sm">
        <button class="btn btn-outline btn-sm" onclick="openEditStudent('${s._id}')">✏️ Edit</button>
        <button class="btn btn-danger btn-sm" onclick="deleteStudent('${s._id}','${s.name}')">🗑️ Remove</button>
      </td>
    </tr>
  `).join("");
}

window.openCreateStudent = function() {
  document.getElementById("stu-id").value = "";
  document.getElementById("student-form").reset();
  document.getElementById("stu-pw").required = true;
  document.getElementById("stu-pw").placeholder = "Student password";
  document.getElementById("stu-modal-title").textContent = "Add Student";
  openModal('student-modal');
};

window.openEditStudent = function(id) {
  const s = _students.find(x => x._id === id);
  if (!s) return;
  document.getElementById("stu-id").value = s._id;
  document.getElementById("stu-name").value = s.name;
  document.getElementById("stu-email").value = s.email;
  document.getElementById("stu-reg").value = s.reg_no;
  document.getElementById("stu-dept").value = s.department;
  document.getElementById("stu-pw").required = false; 
  document.getElementById("stu-pw").placeholder = "Leave blank to keep unchanged";
  document.getElementById("stu-modal-title").textContent = "Edit Student";
  openModal('student-modal');
};

window.deleteStudent = async function(id, name) {
  if (!confirm(`Delete student "${name}" permanently? This action will DESTROY all associated papers and results for this student instantly. Proceed?`)) return;
  try {
    await window.adminAPI.deleteStudent(id);
    loadStudents(); loadStats();
  } catch(e) { alert("Error: " + e.message); }
};

document.getElementById("student-form")?.addEventListener("submit", async e => {
  e.preventDefault();
  const err = document.getElementById("stu-form-error");
  err.style.display = "none";
  try {
    const id = document.getElementById("stu-id").value;
    const pay = {
      name: document.getElementById("stu-name").value,
      email: document.getElementById("stu-email").value,
      reg_no: document.getElementById("stu-reg").value,
      department: document.getElementById("stu-dept").value,
    };
    const p = document.getElementById("stu-pw").value;
    if (p) pay.password = p; // Send password only if typed 
    
    if (id) await window.adminAPI.updateStudent(id, pay);
    else await window.adminAPI.createStudent(pay);
    
    closeModal("student-modal");
    loadStudents(); loadStats();
    e.target.reset();
  } catch (ex) { err.textContent = ex.message; err.style.display = "flex"; }
});

// ─── Publish ─────────────────────────────────────────────────────────────────
window.loadPublishList = async function() {
  const el = document.getElementById("publish-list");
  const activeExams = _exams.filter(e => e.status !== "pending");
  if (!activeExams.length) {
    el.innerHTML = `<div class="card"><p>No evaluated or published exams found.</p></div>`;
    return;
  }

  el.innerHTML = `<div class="spinner"></div>`;
  let html = "";

  for (const e of activeExams) {
    let resultsHtml = `<p style="color:var(--text-muted);font-size:0.85rem">No papers evaluated yet.</p>`;
    let unverifiedCount = 0;
    try {
      const results = await window.adminAPI.examResults(e._id);
      if (results.length > 0) {
        unverifiedCount = results.filter(r => r.status === "evaluated").length;
        resultsHtml = `
          <div style="overflow-x:auto; margin: 12px 0;">
            <table style="width:100%; font-size: 0.85rem; border-collapse: collapse;">
              <thead style="background:var(--bg-surface); text-align:left;">
                <tr><th style="padding:8px">Student</th><th style="padding:8px">Reg No</th><th style="padding:8px">Marks</th><th style="padding:8px">Verification Status</th><th style="padding:8px">Action</th></tr>
              </thead>
              <tbody>
                ${results.map(r => {
                  const vStatus = r.status === "verified" || r.status === "published" || r.published ? `<span style="color:var(--success)">✅ Verified</span>` : `<span style="color:var(--danger)">⚠️ AI Only (Unverified)</span>`;
                  
                  const individualBtn = r.published 
                    ? `<button class="btn btn-danger btn-sm" style="padding:4px 8px;font-size:0.75rem;margin-right:4px;" onclick="revokeIndividual('${r._id}')">⛔ Revoke</button>`
                    : `<button class="btn btn-success btn-sm" style="padding:4px 8px;font-size:0.75rem;margin-right:4px;" onclick="publishIndividual('${r._id}', '${r.status}')">🚀 Publish</button>`;

                  return `
                  <tr style="border-bottom: 1px solid var(--border-color);">
                    <td style="padding:8px"><strong>${r.student_name || "—"}</strong></td>
                    <td style="padding:8px">${r.reg_no || "—"}</td>
                    <td style="padding:8px"><span class="badge ${r.percentage >= 50 ? 'badge-primary' : 'badge-danger'}">${r.percentage}%</span></td>
                    <td style="padding:8px">${vStatus}</td>
                    <td style="padding:8px" class="flex">
                        ${individualBtn}
                        <button class="btn btn-outline btn-sm" style="padding:4px 8px;font-size:0.75rem;" onclick="deleteAdminResult('${r._id}')">🗑️ Delete</button>
                    </td>
                  </tr>
                `}).join("")}
              </tbody>
            </table>
          </div>`;
      }
    } catch(err) {
      resultsHtml = `<p style="color:var(--danger);font-size:0.85rem">Failed to load papers.</p>`;
    }

    const btnHTML = e.status !== "published" 
      ? `<button class="btn btn-success mt" onclick="publishExam('${e._id}', ${unverifiedCount})">🚀 Publish All to Students</button>` 
      : `<button class="btn btn-danger mt" onclick="revokeExam('${e._id}')">⚠️ Revoke Published Results</button>`;

    html += `
      <div class="card" style="width: 100%; max-width: 900px;">
        <div class="flex-between mb">
          <div>
            <h3 style="margin-bottom:4px">${e.title}</h3>
            <div style="color:var(--text-muted);font-size:0.875rem">${e.course_code} · ${e.department}</div>
          </div>
          ${statusBadge(e.status)}
        </div>
        ${resultsHtml}
        ${btnHTML}
      </div>
    `;
  }
  el.innerHTML = html;
};

window.publishExam = async function(examId, unverifiedCount) {
  if (unverifiedCount > 0) {
     if (!confirm(`Warning: ${unverifiedCount} papers have NOT been verified by Faculty. Are you sure you want to release these AI scores?`)) return;
  } else {
     if (!confirm("Publish all verified results for this exam? Students will be able to view their marks.")) return;
  }
  
  try {
    const res = await window.adminAPI.publishResults(examId);
    alert(res.message);
    loadExams();
  } catch(e) {
    alert("Error: " + e.message);
  }
};

window.revokeExam = async function(examId) {
  if (!confirm("Are you sure you want to revoke these results? They will become immediately hidden from students.")) return;
  try {
    const res = await window.adminAPI.revokeResults(examId);
    alert(res.message);
    loadExams();
  } catch(e) {
    alert("Error: " + e.message);
  }
};

window.publishIndividual = async function(id, status) {
  if (status !== 'verified' && status !== 'published') {
      if (!confirm("This paper is Unverified (AI Only). Are you sure you want to individually release these marks?")) return;
  }
  try {
    const res = await window.adminAPI.publishIndividualResult(id);
    alert(res.message);
    loadExams();
  } catch(e) {
    alert("Error: " + e.message);
  }
};

window.revokeIndividual = async function(id) {
  if (!confirm("Revoke this individual result? It will be immediately hidden from the student.")) return;
  try {
    const res = await window.adminAPI.revokeIndividualResult(id);
    alert(res.message);
    loadExams();
  } catch(e) {
    alert("Error: " + e.message);
  }
};

window.deleteAdminResult = async function(id) {
  if (!confirm("Delete this result permanently? The paper will revert back to 'pending' state for Faculty re-evaluation.")) return;
  try {
    await window.adminAPI.deleteResult(id);
    loadExams();
  } catch(e) {
    alert("Error: " + e.message);
  }
};
