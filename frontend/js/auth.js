/**
 * auth.js — Login page and OTP page logic.
 * Works on both index.html (login) and otp.html (OTP verification).
 */

// ─── Shared Helpers ───────────────────────────────────────────────────────────

function showError(wrapId, msgId, message) {
  const wrap = document.getElementById(wrapId);
  const msg  = document.getElementById(msgId);
  if (wrap && msg) { msg.textContent = message; wrap.classList.add("show"); }
}
function hideError(wrapId) {
  const wrap = document.getElementById(wrapId);
  if (wrap) wrap.classList.remove("show");
}
function setLoading(btnId, spinnerId, textId, loading) {
  const btn     = document.getElementById(btnId);
  const spinner = document.getElementById(spinnerId);
  const text    = document.getElementById(textId);
  if (btn)     btn.disabled = loading;
  if (spinner) spinner.style.display = loading ? "block" : "none";
  if (text)    text.style.opacity = loading ? "0.5" : "1";
}


// ─── LOGIN PAGE ──────────────────────────────────────────────────────────────

const loginForm = document.getElementById("login-form");
if (loginForm) {
  // If already logged in, redirect
  if (window.Auth && window.Auth.isLoggedIn()) {
    window.redirectByRole();
  }

  // Role selector
  window.selectRole = function(role, btn) {
    document.querySelectorAll(".role-btn").forEach(b => b.classList.remove("active"));
    btn.classList.add("active");
    const otpInfo = document.getElementById("otp-info");
    if (otpInfo) {
      otpInfo.style.display = (role === "faculty" || role === "admin") ? "block" : "none";
    }
  };

  // Password toggle
  const pwToggle = document.getElementById("pw-toggle");
  const pwInput  = document.getElementById("password");
  if (pwToggle && pwInput) {
    pwToggle.addEventListener("click", () => {
      const isPass = pwInput.type === "password";
      pwInput.type = isPass ? "text" : "password";
      pwToggle.textContent = isPass ? "🙈" : "👁️";
    });
  }

  // Form submit
  loginForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    hideError("login-error");

    const email    = document.getElementById("email").value.trim();
    const password = document.getElementById("password").value;
    const role     = document.querySelector(".role-btn.active")?.dataset.role || "student";

    if (!email || !password) {
      showError("login-error", "login-error-msg", "Please enter your email and password.");
      return;
    }

    setLoading("login-btn", "login-spinner", "login-btn-text", true);
    try {
      const data = await window.authAPI.login(email, password);

      if (data.status === "otp_required") {
        // Save email for OTP page
        sessionStorage.setItem("otp_email", data.email);
        window.location.href = "otp.html";
      } else if (data.status === "success") {
        // Student direct login
        window.Auth.setToken(data.token);
        window.Auth.setRole(data.role);
        window.Auth.setName(data.name);
        window.Auth.setEmail(email);
        window.redirectByRole(data.role);
      }
    } catch (err) {
      showError("login-error", "login-error-msg", err.message || "Login failed. Please try again.");
    } finally {
      setLoading("login-btn", "login-spinner", "login-btn-text", false);
    }
  });
}


// ─── OTP PAGE ─────────────────────────────────────────────────────────────────

const otpForm = document.getElementById("otp-form");
if (otpForm) {
  const email = sessionStorage.getItem("otp_email") || "";

  // Show email
  const emailDisplay = document.getElementById("otp-email-display");
  if (emailDisplay) emailDisplay.textContent = email || "your email";

  if (!email) {
    // No email in session — back to login
    window.location.href = "index.html";
  }

  // ── OTP digit inputs auto-focus ─────────────────────────
  const digits = document.querySelectorAll(".otp-digit");
  digits.forEach((input, i) => {
    input.addEventListener("input", () => {
      // Only allow digits
      input.value = input.value.replace(/\D/g, "");
      if (input.value.length === 1) {
        input.classList.add("filled");
        if (i + 1 < digits.length) digits[i + 1].focus();
      } else {
        input.classList.remove("filled");
      }
    });
    input.addEventListener("keydown", (e) => {
      if (e.key === "Backspace" && !input.value && i > 0) {
        digits[i - 1].focus();
        digits[i - 1].value = "";
        digits[i - 1].classList.remove("filled");
      }
    });
    input.addEventListener("paste", (e) => {
      e.preventDefault();
      const pasted = (e.clipboardData || window.clipboardData).getData("text").replace(/\D/g, "");
      [...pasted.slice(0, 6)].forEach((ch, j) => {
        if (digits[j]) { digits[j].value = ch; digits[j].classList.add("filled"); }
      });
      const lastFilled = Math.min(pasted.length, 5);
      if (digits[lastFilled]) digits[lastFilled].focus();
    });
  });

  function getOtp() {
    return [...digits].map(d => d.value).join("");
  }

  // ── Countdown Timer ─────────────────────────────────────
  let timerSeconds = 10 * 60; // 10 minutes
  const timerEl = document.getElementById("timer-val");
  const resendLink = document.getElementById("resend-link");

  const timerInterval = setInterval(() => {
    timerSeconds--;
    if (timerSeconds <= 0) {
      clearInterval(timerInterval);
      if (timerEl) timerEl.textContent = "Expired";
      if (resendLink) resendLink.style.color = "var(--accent)";
    } else {
      const m = Math.floor(timerSeconds / 60).toString().padStart(2, "0");
      const s = (timerSeconds % 60).toString().padStart(2, "0");
      if (timerEl) timerEl.textContent = `${m}:${s}`;
    }
  }, 1000);

  // ── Resend OTP ───────────────────────────────────────────
  window.resendOtp = async function() {
    hideError("otp-error");
    try {
      await window.authAPI.resendOtp(email);
      timerSeconds = 10 * 60;
      digits.forEach(d => { d.value = ""; d.classList.remove("filled"); });
      digits[0].focus();
      // Brief success flash
      const timerDiv = document.getElementById("otp-timer");
      if (timerDiv) { timerDiv.style.color = "var(--success)"; setTimeout(() => timerDiv.style.color = "", 2000); }
    } catch (err) {
      showError("otp-error", "otp-error-msg", err.message || "Failed to resend OTP.");
    }
  };

  // ── Verify OTP ───────────────────────────────────────────
  otpForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    hideError("otp-error");

    const otp = getOtp();
    if (otp.length < 6) {
      showError("otp-error", "otp-error-msg", "Please enter all 6 digits of your OTP.");
      return;
    }

    setLoading("verify-btn", "verify-spinner", "verify-btn-text", true);
    try {
      const data = await window.authAPI.verifyOtp(email, otp);
      window.Auth.setToken(data.token);
      window.Auth.setRole(data.role);
      window.Auth.setName(data.name);
      window.Auth.setEmail(email);
      sessionStorage.removeItem("otp_email");
      clearInterval(timerInterval);
      window.redirectByRole(data.role);
    } catch (err) {
      showError("otp-error", "otp-error-msg", err.message || "OTP verification failed.");
      // Shake effect
      digits.forEach(d => { d.style.borderColor = "var(--danger)"; });
      setTimeout(() => digits.forEach(d => d.classList.contains("filled") || (d.style.borderColor = "")), 1500);
    } finally {
      setLoading("verify-btn", "verify-spinner", "verify-btn-text", false);
    }
  });

  digits[0].focus();
}

// ─── REGISTER PAGE ────────────────────────────────────────────────────────────

const registerForm = document.getElementById("register-form");
if (registerForm) {
  // Role selector setup
  window.selectRole = function(role, btn) {
    document.querySelectorAll(".role-btn").forEach(b => b.classList.remove("active"));
    btn.classList.add("active");
  };

  // Password toggle
  const pwToggle = document.getElementById("pw-toggle");
  const pwInput  = document.getElementById("password");
  if (pwToggle && pwInput) {
    pwToggle.addEventListener("click", () => {
      const isPass = pwInput.type === "password";
      pwInput.type = isPass ? "text" : "password";
      pwToggle.textContent = isPass ? "🙈" : "👁️";
    });
  }

  // Form submit
  registerForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    hideError("register-error");

    const name     = document.getElementById("name").value.trim();
    const email    = document.getElementById("email").value.trim();
    const password = document.getElementById("password").value;
    const role     = document.querySelector(".role-btn.active")?.dataset.role || "student";

    if (!name || !email || !password) {
      showError("register-error", "register-error-msg", "Please fill in all fields.");
      return;
    }

    setLoading("register-btn", "register-spinner", "register-btn-text", true);
    
    try {
      const data = await window.authAPI.register({ name, email, password, role });
      
      // Successfully registered - show success and redirect
      if (data.status === "success") {
        const errorWrap = document.getElementById("register-error");
        const msg = document.getElementById("register-error-msg");
        errorWrap.classList.remove("alert-error");
        errorWrap.classList.add("alert", "show");
        errorWrap.style.background = "var(--success)";
        errorWrap.style.color = "white";
        msg.textContent = "Registration successful! Redirecting to login...";
        
        setTimeout(() => {
          window.location.href = "index.html";
        }, 2000);
      }
    } catch (err) {
      showError("register-error", "register-error-msg", err.message || "Registration failed.");
    } finally {
      setLoading("register-btn", "register-spinner", "register-btn-text", false);
    }
  });
}

