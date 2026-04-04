/**
 * student.js — Student dashboard logic.
 */
let _currentResultId = null;

window.addEventListener("DOMContentLoaded", () => {
  if (!window.guardRoute("student")) return;
  loadProfile();
  loadResults();
  loadRevaluations();
});

// ─── Navigation ───────────────────────────────────────────────────────────────
const sections = ["results", "result-detail", "revaluation", "profile"];
const titles = {
  results:         ["My Results",       "View your AI-evaluated exam results"],
  "result-detail": ["Result Detail",    "Detailed question-by-question breakdown"],
  revaluation:     ["Revaluation",      "Track your revaluation requests"],
  profile:         ["My Profile",       "Your account information"],
};

window.showSection = function(id) {
  sections.forEach(s => {
    const sec = document.getElementById(`sec-${s}`);
    const nav = document.getElementById(`nav-${s.replace("-detail", "")}`);
    if (sec) sec.style.display = s === id ? "" : "none";
    if (nav && !s.includes("-detail")) nav.classList.toggle("active", s === id);
  });
  const [t, sub] = titles[id] || ["", ""];
  document.getElementById("section-title").textContent = t;
  document.getElementById("section-sub").textContent = sub;
};

window.logout = () => { window.Auth.clear(); window.location.href = "../index.html"; };

// ─── Profile ─────────────────────────────────────────────────────────────────
async function loadProfile() {
  try {
    const p = await window.studentAPI.profile();
    const initial = (p.name || "S").charAt(0).toUpperCase();
    document.getElementById("stu-avatar").textContent = initial;
    document.getElementById("stu-name").textContent = p.name || "Student";
    document.getElementById("stu-reg").textContent = p.reg_no || "";
    document.getElementById("profile-avatar-large").textContent = initial;
    document.getElementById("profile-name").textContent = p.name || "—";
    document.getElementById("profile-email").textContent = p.email || "—";
    document.getElementById("profile-reg").textContent = p.reg_no || "—";
    document.getElementById("profile-dept").textContent = p.department || "—";
  } catch (e) { console.error("Profile error", e); }
}

// ─── Results ─────────────────────────────────────────────────────────────────
let _results = [];
async function loadResults() {
  const grid = document.getElementById("results-grid");
  try {
    _results = await window.studentAPI.myResults();
    if (!_results.length) {
      grid.innerHTML = "";
      document.getElementById("no-results").style.display = "block";
      return;
    }
    grid.innerHTML = _results.map(r => resultCard(r)).join("");
  } catch (e) {
    grid.innerHTML = `<div class="alert alert-error">⚠️ ${e.message}</div>`;
  }
}

function resultCard(r) {
  const pct = r.percentage || 0;
  const gradeColor = pct >= 75 ? "var(--success)" : pct >= 50 ? "var(--warning)" : "var(--danger)";
  return `
    <div class="result-card" onclick="viewResultDetail('${r._id}')">
      <div class="flex-between mb-sm">
        <span class="badge badge-${pct>=75?'success':pct>=50?'warning':'danger'}">${r.overall_grade || "—"}</span>
        <span style="font-size:0.75rem;color:var(--text-muted)">${r.evaluated_at ? new Date(r.evaluated_at).toLocaleDateString() : ""}</span>
      </div>
      <h3 style="margin-bottom:4px;">Exam Result</h3>
      <p style="font-size:0.8rem;margin-bottom:16px">Exam ID: ${r.exam_id}</p>
      <div class="result-score">${r.total_marks}</div>
      <div style="font-size:0.8rem;color:var(--text-secondary);margin-bottom:12px">/ ${r.max_marks} marks</div>
      <div class="progress-bar">
        <div class="progress-fill" style="width:${pct}%;background:linear-gradient(90deg, ${gradeColor}, ${gradeColor}88)"></div>
      </div>
      <div style="font-size:0.75rem;color:var(--text-muted);margin-top:4px">${pct}% score</div>
      ${r.revaluation_status ? `<div class="mt-sm"><span class="badge badge-warning">Revaluation: ${r.revaluation_status}</span></div>` : ""}
    </div>
  `;
}

window.viewResultDetail = async function(resultId) {
  _currentResultId = resultId;
  showSection("result-detail");
  const r = _results.find(x => x._id === resultId);
  if (!r) return;

  document.getElementById("detail-exam-title").textContent = `Exam: ${r.exam_id}`;
  document.getElementById("detail-meta").textContent = `Evaluated: ${r.evaluated_at ? new Date(r.evaluated_at).toLocaleDateString() : "—"}`;
  document.getElementById("detail-score").textContent = r.total_marks;
  document.getElementById("detail-max").textContent = `/ ${r.max_marks} marks`;
  document.getElementById("detail-grade").textContent = r.overall_grade || "—";
  document.getElementById("detail-progress").style.width = `${r.percentage}%`;
  document.getElementById("detail-pct").textContent = `${r.percentage}% overall score`;

  // Render questions
  const breakdown = document.getElementById("question-breakdown");
  breakdown.innerHTML = (r.evaluation || []).map(q => questionCard(q)).join("");

  // Show/hide revaluation button
  const revalBtn = document.getElementById("reval-request-btn");
  if (r.revaluation_status) {
    revalBtn.textContent = `🔁 Revaluation: ${r.revaluation_status}`;
    revalBtn.disabled = true;
  } else {
    revalBtn.textContent = "🔁 Request Revaluation";
    revalBtn.disabled = false;
  }
};

function questionCard(q) {
  const ratio = q.max_marks ? q.marks / q.max_marks : 0;
  const pct = Math.round(ratio * 100);
  let gradeColor = "var(--danger)";
  if (pct >= 80) gradeColor = "var(--success)";
  else if (pct >= 50) gradeColor = "var(--warning)";

  return `
    <div class="result-detail-card fade-in">
      <div class="q-row">
        <div class="q-info">
          <span style="font-weight:700;color:var(--primary-light);font-size:0.9rem">Question ${q.question_no}</span>
          <span class="badge ${q.grade ? gradeBadgeClass(q.grade) : 'badge-muted'}" style="margin-left:8px">${q.grade || "—"}</span>
          <div style="font-size:0.85rem;color:var(--text-secondary);margin-top:8px;background:var(--bg-surface);padding:10px;border-radius:8px;line-height:1.6">
            ${q.student_answer || "<em style='color:var(--text-muted)'>No answer recorded</em>"}
          </div>
          <div style="font-size:0.78rem;color:var(--text-muted);border-left:3px solid var(--primary);padding-left:10px;margin-top:10px">
            <strong>AI Feedback:</strong> ${q.rationale || "—"}
          </div>
        </div>
        <div class="marks-display">
          <div class="marks-num" style="color:${gradeColor}">${q.marks}</div>
          <div class="marks-max">/ ${q.max_marks}</div>
          <div class="progress-bar mt-sm" style="width:70px">
            <div class="progress-fill" style="width:${pct}%;background:${gradeColor}"></div>
          </div>
          <div style="font-size:0.7rem;color:var(--text-muted);margin-top:3px">${pct}%</div>
        </div>
      </div>
    </div>
  `;
}

function gradeBadgeClass(grade) {
  if (!grade) return "badge-muted";
  if (grade.includes("Excellent")) return "badge-success";
  if (grade.includes("Good")) return "badge-accent";
  if (grade.includes("Average")) return "badge-primary";
  if (grade.includes("Below")) return "badge-warning";
  return "badge-danger";
}

// ─── Revaluation ─────────────────────────────────────────────────────────────
async function loadRevaluations() {
  const list = document.getElementById("reval-list");
  try {
    const rvs = await window.studentAPI.myRevals();
    if (!rvs.length) {
      list.innerHTML = `<div class="card"><p>No revaluation requests submitted yet.</p></div>`;
      return;
    }
    list.innerHTML = rvs.map(rv => `
      <div class="card">
        <div class="flex-between mb-sm">
          <span style="font-weight:600">Revaluation Request</span>
          <span class="badge badge-${rv.status==='completed'?'success':rv.status==='in_review'?'warning':'muted'}">${rv.status}</span>
        </div>
        <p style="font-size:0.85rem;margin-bottom:8px">${rv.reason}</p>
        <div style="font-size:0.75rem;color:var(--text-muted)">Requested: ${rv.requested_at ? new Date(rv.requested_at).toLocaleDateString() : "—"}</div>
      </div>
    `).join("");
  } catch (e) { list.innerHTML = `<div class="alert alert-error">${e.message}</div>`; }
}

window.openRevalModal = function() {
  if (!_currentResultId) return;
  document.getElementById("reval-modal").classList.add("open");
};

window.closeModal = id => document.getElementById(id)?.classList.remove("open");

document.querySelectorAll(".modal-overlay").forEach(overlay =>
  overlay.addEventListener("click", e => { if (e.target === overlay) overlay.classList.remove("open"); })
);

window.submitRevaluation = async function() {
  const reason = document.getElementById("reval-reason").value.trim();
  const msg = document.getElementById("reval-msg");
  if (!reason) { msg.innerHTML = `<div class="alert alert-error">Please provide a reason.</div>`; msg.style.display="block"; return; }
  try {
    await window.studentAPI.applyReval(_currentResultId, reason);
    msg.innerHTML = `<div class="alert alert-success">✅ Revaluation request submitted!</div>`;
    msg.style.display = "block";
    setTimeout(() => { window.closeModal("reval-modal"); loadResults(); loadRevaluations(); }, 2000);
  } catch (e) {
    msg.innerHTML = `<div class="alert alert-error">⚠️ ${e.message}</div>`;
    msg.style.display = "block";
  }
};
