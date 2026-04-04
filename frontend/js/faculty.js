/**
 * faculty.js — Faculty dashboard logic.
 */
window.addEventListener("DOMContentLoaded", () => {
  if (!window.guardRoute("faculty")) return;
  const name = window.Auth.getName() || "Faculty";
  document.getElementById("fac-name").textContent = name;
  document.getElementById("fac-avatar").textContent = name.charAt(0).toUpperCase();
  loadMyExams();
});

// ─── Navigation ───────────────────────────────────────────────────────────────
const sections = ["exams", "submissions", "evaluate", "verify", "upload", "answer-key", "revals"];
const titles = {
  "exams":       ["My Exams",       "View and manage your assigned exams"],
  "submissions": ["Submissions",    "Browse student answer sheets"],
  "evaluate":    ["Evaluate",       "Run AI evaluation on submissions"],
  "verify":      ["Verify Marks",   "Review and approve AI-evaluated marks"],
  "upload":      ["Upload Papers",  "Upload scanned student answer sheets"],
  "answer-key":  ["Answer Key",     "Upload structured answer key for evaluation"],
  "revals":      ["Revaluations",   "Review and resolve student disputes"],
};

window.showSection = function(id) {
  sections.forEach(s => {
    const sec = document.getElementById(`sec-${s}`);
    const nav = document.getElementById(`nav-${s}`);
    if (sec) sec.style.display = s === id ? "" : "none";
    if (nav) nav.classList.toggle("active", s === id);
  });
  const [t, sub] = titles[id] || ["", ""];
  document.getElementById("section-title").textContent = t;
  document.getElementById("section-sub").textContent = sub;
  if (id === "submissions" || id === "evaluate") populateExamDropdowns();
  if (id === "upload" || id === "answer-key") populateUploadDropdowns();
  if (id === "revals") loadRevaluations();
};

window.logout = () => { window.Auth.clear(); window.location.href = "../index.html"; };

// ─── Load Exams ───────────────────────────────────────────────────────────────
let _exams = [];
async function loadMyExams() {
  try {
    _exams = await window.facultyAPI.myExams();
    renderExamCards();
    populateExamDropdowns();
    populateUploadDropdowns();
  } catch (e) { console.error("Exam load error", e); }
}

function examStatusBadge(status) {
  const map = { pending:"muted", evaluating:"warning", evaluated:"primary", published:"success" };
  return `<span class="badge badge-${map[status]||"muted"}">${status}</span>`;
}

function renderExamCards() {
  const grid = document.getElementById("exam-cards");
  if (!_exams.length) {
    grid.innerHTML = `<div class="card"><p>No exams assigned to you yet.</p></div>`;
    return;
  }
  grid.innerHTML = _exams.map(e => `
    <div class="card" onclick="loadExamDetail('${e._id}')">
      <div class="flex-between mb-sm">
        ${examStatusBadge(e.status)}
        <span class="badge badge-muted">${e.course_code}</span>
      </div>
      <h3 style="margin-bottom:6px">${e.title}</h3>
      <p style="font-size:0.875rem;margin-bottom:14px">${e.department} · ${e.date || ""}</p>
      <div class="flex flex-gap-sm">
        <button class="btn btn-primary btn-sm" onclick="event.stopPropagation();window.showSection('evaluate')">🧠 Evaluate</button>
        <button class="btn btn-ghost btn-sm" onclick="event.stopPropagation();window.showSection('answer-key')">🗝️ Answer Key</button>
      </div>
    </div>
  `).join("");
}

function populateExamDropdowns() {
  [
    document.getElementById("sub-exam-select"),
    document.getElementById("eval-exam-select"),
    document.getElementById("verify-exam-select"),
  ].forEach(sel => {
    if (!sel) return;
    sel.innerHTML = `<option value="">Select exam...</option>` +
      _exams.map(e => `<option value="${e._id}">${e.title}</option>`).join("");
  });
}

function populateUploadDropdowns() {
  [
    document.getElementById("up-exam-select"),
    document.getElementById("key-exam-select"),
  ].forEach(sel => {
    if (!sel) return;
    sel.innerHTML = `<option value="">Select exam...</option>` +
      _exams.map(e => `<option value="${e._id}">${e.title}</option>`).join("");
  });
}

// ─── Submissions ─────────────────────────────────────────────────────────────
let _submissions = [];
window.loadSubmissions = async function(examId) {
  if (!examId) return;
  const tbody = document.getElementById("submissions-tbody");
  tbody.innerHTML = `<tr><td colspan="5" style="color:var(--text-muted);text-align:center">Loading...</td></tr>`;
  try {
    _submissions = await window.facultyAPI.submissions(examId);
    if (!_submissions.length) {
      tbody.innerHTML = `<tr><td colspan="5" style="text-align:center;color:var(--text-muted)">No submissions for this exam</td></tr>`;
      return;
    }
    tbody.innerHTML = _submissions.map(s => `
      <tr>
        <td><strong>${s.student_name || "—"}</strong></td>
        <td>${s.reg_no || "—"}</td>
        <td>${examStatusBadge(s.status)}</td>
        <td style="font-size:0.78rem;color:var(--text-muted)">${s.uploaded_at ? new Date(s.uploaded_at).toLocaleDateString() : "—"}</td>
        <td>
          <button class="btn btn-primary btn-sm" onclick="runEvalForSub('${s._id}')">🧠 Evaluate</button>
        </td>
      </tr>
    `).join("");
  } catch (e) {
    tbody.innerHTML = `<tr><td colspan="5" style="color:var(--danger)">${e.message}</td></tr>`;
  }
};

// ─── Evaluate ─────────────────────────────────────────────────────────────────
window.loadSubsForEval = async function(examId) {
  if (!examId) return;
  const sel = document.getElementById("eval-sub-select");
  sel.innerHTML = `<option>Loading...</option>`;
  const subs = await window.facultyAPI.submissions(examId).catch(() => []);
  sel.innerHTML = `<option value="">Select submission...</option>` +
    subs.map(s => `<option value="${s._id}">${s.student_name || s.reg_no || s._id} (${s.status})</option>`).join("");
};

window.runEvaluation = async function() {
  const subId = document.getElementById("eval-sub-select").value;
  window.runEvalForSub(subId);
};

window.runEvalForSub = async function(subId) {
  if (!subId) { alert("Please select a submission."); return; }
  const btn = document.getElementById("run-eval-btn");
  const area = document.getElementById("eval-result-area");
  area.style.display = "none";
  btn.disabled = true;
  btn.innerHTML = `<span class="spinner"></span> Running AI Evaluation...`;
  try {
    const res = await window.facultyAPI.evaluate(subId);
    area.style.display = "block";
    area.innerHTML = `
      <div class="card fade-in">
        <h3 style="margin-bottom:12px">✅ Evaluation Complete</h3>
        <div class="grid-3">
          <div class="stat-card"><div class="stat-icon green">📊</div>
            <div><div class="stat-value">${res.result.total_marks}</div><div class="stat-label">Marks Obtained</div></div></div>
          <div class="stat-card"><div class="stat-icon purple">📋</div>
            <div><div class="stat-value">${res.result.max_marks}</div><div class="stat-label">Total Marks</div></div></div>
          <div class="stat-card"><div class="stat-icon teal">%</div>
            <div><div class="stat-value">${res.result.percentage}%</div><div class="stat-label">Score</div></div></div>
        </div>
        <p class="mt" style="color:var(--text-secondary)">Go to <strong>Verify Marks</strong> to review and approve this result.</p>
      </div>`;
  } catch (e) {
    area.style.display = "block";
    area.innerHTML = `<div class="alert alert-error">⚠️ Evaluation failed: ${e.message}</div>`;
  } finally {
    btn.disabled = false;
    btn.innerHTML = "▶️ Run AI Evaluation";
  }
};

// ─── Verify Marks ─────────────────────────────────────────────────────────────
window.loadResultsForVerify = async function(examId) {
  if (!examId) return;
  const sel = document.getElementById("verify-result-select");
  sel.innerHTML = `<option>Loading...</option>`;
  try {
    const results = await window.facultyAPI.examResults(examId);
    if (!results.length) {
      sel.innerHTML = `<option value="">No evaluated papers found</option>`;
      return;
    }
    sel.innerHTML = `<option value="">Select paper...</option>` +
      results.map(r => `<option value="${r._id}">${r.student_name || r.reg_no} (${r.percentage}%)</option>`).join("");
  } catch (e) {
    sel.innerHTML = `<option value="">Error loading</option>`;
  }
};

window.loadResult = async function(id) {
  if (!id) return;
  const area = document.getElementById("verify-area");
  area.innerHTML = `<div class="spinner" style="margin:24px auto"></div>`;
  try {
    const r = await window.facultyAPI.getResult(id);
    renderVerifyArea(r);
  } catch (e) {
    area.innerHTML = `<div class="alert alert-error">⚠️ ${e.message}</div>`;
  }
};

function renderVerifyArea(result, areaId = "verify-area") {
  const area = document.getElementById(areaId);
  const overrides = {};
  area.innerHTML = `
    <div class="card mb">
      <div class="flex-between flex-wrap" style="gap:12px">
        <div>
          <h3>${result.student_name || "Student"} — ${result.reg_no || ""}</h3>
          <div style="color:var(--text-muted);font-size:0.8rem">Result ID: ${result._id}</div>
        </div>
        <div class="flex flex-gap-sm">
          <span class="badge badge-primary">${result.total_marks} / ${result.max_marks}</span>
          <span class="badge badge-accent">${result.percentage}%</span>
        </div>
      </div>
    </div>
    ${(result.evaluation || []).map(q => `
      <div class="card mb">
        <div class="flex-between mb-sm">
          <span style="font-weight:700;color:var(--primary-light)">Q${q.question_no}</span>
          <div class="flex flex-gap-sm" style="align-items:center">
            <label style="font-size:0.78rem;color:var(--text-muted)">Override:</label>
            <input
              type="number"
              class="mark-input"
              id="override-${q.question_no}"
              value="${q.marks}"
              min="0" max="${q.max_marks}"
              step="0.5"
              onchange="overrides[${q.question_no}]=this.value"
            />
            <span style="font-size:0.8rem;color:var(--text-muted)">/ ${q.max_marks}</span>
            <span class="badge ${gradeBadgeClass(q.grade)}">${q.grade}</span>
          </div>
        </div>
        <div style="font-size:0.85rem;color:var(--text-secondary);margin-bottom:8px;background:var(--bg-surface);padding:10px;border-radius:var(--radius-sm)">${q.student_answer || "(no answer)"}</div>
        <div style="font-size:0.78rem;color:var(--text-muted);border-left:3px solid var(--primary);padding-left:10px">${q.rationale || ""}</div>
      </div>
    `).join("")}
    <div class="flex flex-gap-sm">
      <button class="btn btn-success" onclick="submitVerify('${result._id}', '${areaId}')">✅ Approve & Verify</button>
      <button class="btn btn-danger" onclick="deleteFacultyResult('${result._id}')">🗑️ Drop & Restart</button>
      <button class="btn btn-ghost" onclick="document.getElementById('${areaId}').innerHTML=''">✕ Cancel</button>
    </div>
  `;
}

function gradeBadgeClass(grade) {
  if (!grade) return "badge-muted";
  if (grade.includes("Excellent")) return "badge-success";
  if (grade.includes("Good")) return "badge-accent";
  if (grade.includes("Average")) return "badge-primary";
  return "badge-danger";
}

window.submitVerify = async function(resultId, areaId = 'verify-area') {
  const area = document.getElementById(areaId);
  // Collect current input values
  const inputs = area.querySelectorAll(".mark-input");
  const ov = {};
  inputs.forEach(inp => {
    const qno = inp.id.replace("override-", "");
    ov[qno] = parseFloat(inp.value);
  });
  try {
    const res = await window.facultyAPI.verifyResult(resultId, ov);
    area.innerHTML = `<div class="alert alert-success">✅ Result verified! Total: ${res.total_marks} marks.</div>`;
    // If we're inside the revaluations tab, update the list 
    if (areaId === 'revals-verify-area') {
       setTimeout(() => loadRevaluations(), 1500);
    }
  } catch (e) {
    area.innerHTML += `<div class="alert alert-error mt-sm">⚠️ ${e.message}</div>`;
  }
};

window.deleteFacultyResult = async function(id) {
  if (!confirm("Are you sure you want to permanently wipe this AI evaluation? The paper will return to 'pending' state.")) return;
  try {
    const res = await window.facultyAPI.deleteResult(id);
    alert(res.message);
    document.getElementById('verify-area').innerHTML='';
    loadResultsForVerify(document.getElementById('verify-exam-select').value);
  } catch(e) {
    alert("Error: " + e.message);
  }
};

// ─── File Upload ──────────────────────────────────────────────────────────────
window.handleFileSelect = function(input) {
  const label = document.getElementById("upload-file-name");
  if (input.files.length) label.textContent = "📎 " + input.files[0].name;
};

const dropArea = document.getElementById("upload-drop-area");
if (dropArea) {
  dropArea.addEventListener("dragover", e => { e.preventDefault(); dropArea.classList.add("drag-over"); });
  dropArea.addEventListener("dragleave", () => dropArea.classList.remove("drag-over"));
  dropArea.addEventListener("drop", e => {
    e.preventDefault(); dropArea.classList.remove("drag-over");
    const file = e.dataTransfer.files[0];
    if (file) {
      const fileInput = document.getElementById("file-input");
      const dt = new DataTransfer(); dt.items.add(file); fileInput.files = dt.files;
      window.handleFileSelect(fileInput);
    }
  });
}

document.getElementById("upload-form")?.addEventListener("submit", async e => {
  e.preventDefault();
  const msg = document.getElementById("upload-msg");
  const fd = new FormData();
  fd.append("exam_id", document.getElementById("up-exam-select").value);
  fd.append("student_id", document.getElementById("up-student-id").value);
  fd.append("reg_no", document.getElementById("up-reg-no").value);
  fd.append("student_name", document.getElementById("up-student-name").value);
  const fileInput = document.getElementById("file-input");
  if (!fileInput.files.length) { alert("Please select a file."); return; }
  fd.append("file", fileInput.files[0]);
  msg.innerHTML = `<div class="flex flex-gap-sm"><span class="spinner"></span> Uploading...</div>`;
  msg.style.display = "block";
  try {
    const res = await window.uploadAPI.answerSheet(fd);
    msg.innerHTML = `<div class="alert alert-success">✅ Uploaded! Submission ID: ${res.submission_id}</div>`;
    e.target.reset();
    document.getElementById("upload-file-name").textContent = "";
  } catch (ex) {
    msg.innerHTML = `<div class="alert alert-error">⚠️ ${ex.message}</div>`;
  }
});

// ─── Answer Key Upload ────────────────────────────────────────────────────────
window.submitAnswerKey = async function() {
  const msg = document.getElementById("key-msg");
  const examId = document.getElementById("key-exam-select").value;
  const raw = document.getElementById("answer-key-json").value;
  if (!examId) { alert("Select an exam first."); return; }
  let key;
  try { key = JSON.parse(raw); } catch { alert("Invalid JSON format. Please check your answer key."); return; }
  msg.innerHTML = `<div class="flex flex-gap-sm"><span class="spinner"></span> Saving...</div>`;
  msg.style.display = "block";
  try {
    await window.facultyAPI.uploadAnswerKey(examId, key);
    msg.innerHTML = `<div class="alert alert-success">✅ Answer key saved successfully</div>`;
  } catch (ex) {
    msg.innerHTML = `<div class="alert alert-error">⚠️ ${ex.message}</div>`;
  }
};

window.extractAnswerKeyJSON = async function(input) {
  if (!input.files || !input.files.length) return;
  const msg = document.getElementById("key-extract-msg");
  const textarea = document.getElementById("answer-key-json");
  const file = input.files[0];
  const fd = new FormData();
  fd.append("file", file);
  
  msg.textContent = "⏳ Running OCR & NLP parser...";
  textarea.disabled = true;
  
  try {
    const res = await window.facultyAPI.parseAnswerKeyDoc(fd);
    if (!res.parsed_json || res.parsed_json.length === 0) {
        msg.textContent = "⚠️ Could not auto-detect numbered questions.";
        // Offer raw text as a fallback
        textarea.value = res.raw_text;
    } else {
        textarea.value = JSON.stringify(res.parsed_json, null, 2);
        msg.textContent = "✅ Extraction complete! Please review.";
    }
  } catch (err) {
    msg.textContent = "⚠️ Extraction failed.";
    alert("Extraction Failed: " + err.message);
  } finally {
    textarea.disabled = false;
    input.value = ""; // Reset
  }
};

// ─── Revaluations ─────────────────────────────────────────────────────────────
window.loadRevaluations = async function() {
  const list = document.getElementById("revals-list");
  list.innerHTML = `<div class="spinner"></div>`;
  document.getElementById("revals-verify-area").innerHTML = "";
  try {
    const revals = await window.facultyAPI.getRevaluations();
    if (!revals.length) {
      list.innerHTML = `<div class="card"><p style="color:var(--text-muted);text-align:center">No pending revaluation requests!</p></div>`;
      return;
    }
    list.innerHTML = revals.map(r => `
      <div class="card fade-in" style="border-left: 4px solid var(--accent)">
        <div class="flex-between mb-sm">
          <span style="font-weight:600">Revaluation Request</span>
          <span class="badge badge-warning">Pending Review</span>
        </div>
        <div style="background:var(--bg-surface);padding:12px;border-radius:var(--radius-md);margin-bottom:12px">
          <strong style="color:var(--primary-dark)">Student's Complaint Reason:</strong><br/>
          <span style="color:var(--text-secondary);font-size:0.9rem">${r.reason}</span>
        </div>
        <button class="btn btn-primary" onclick="openRevalResult('${r.result_id}')">🔍 Open & Review AI Paper</button>
      </div>
    `).join("");
  } catch(e) {
    list.innerHTML = `<div class="alert alert-error">⚠️ ${e.message}</div>`;
  }
};

window.openRevalResult = async function(resultId) {
  const area = document.getElementById("revals-verify-area");
  area.innerHTML = `<div class="spinner"></div>`;
  try {
     const r = await window.facultyAPI.getResult(resultId);
     renderVerifyArea(r, "revals-verify-area");
  } catch(e) {
     area.innerHTML = `<div class="alert alert-error">⚠️ ${e.message}</div>`;
  }
};
