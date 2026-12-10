/* ==========================================================
   validation.js - shared form-validation helpers
   Grockers website, Code Miners (CSC-114, Phase 3)
   Used by: contact.js, signup.js, login.js
   ========================================================== */
window.GK = window.GK || {};   // one global name space, so our variables do not clash

/* ---------- validation rules (each returns true when the value is OK) ---------- */
GK.rules = {
  // value is not empty after removing spaces at both ends
  required: function (v) { return v.trim() !== ""; },
  // simple e-mail shape: text@text.domain (no spaces)
  email: function (v) { return /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(v.trim()); },
  // letters (any language), spaces, dots, hyphens and apostrophes only
  personName: function (v) { return /^[\p{L}][\p{L} .'-]*$/u.test(v.trim()); },
  // Pakistani mobile number: 03XX-XXXXXXX, 03XXXXXXXXX or +923XXXXXXXXX
  phone: function (v) { return /^(\+92|0)3\d{2}-?\d{7}$/.test(v.trim()); },
  // at least one letter and one digit
  letterAndDigit: function (v) { return /[A-Za-z]/.test(v) && /\d/.test(v); }
};

/* ---------- show / clear an error message under a field ---------- */
GK.showError = function (input, message) {
  var box = document.getElementById(input.id + "-error");
  input.classList.add("is-invalid");
  input.setAttribute("aria-invalid", "true");
  if (box) { box.textContent = message; }
};
GK.clearError = function (input) {
  var box = document.getElementById(input.id + "-error");
  input.classList.remove("is-invalid");
  input.removeAttribute("aria-invalid");
  if (box) { box.textContent = ""; }
};

/* Check one field against a list of [testFunction, message] pairs.
   The first failing test shows its message. Returns true when all pass. */
GK.checkField = function (input, tests) {
  for (var i = 0; i < tests.length; i++) {
    if (!tests[i][0](input.value)) { GK.showError(input, tests[i][1]); return false; }
  }
  GK.clearError(input);
  return true;
};

/* Validate when the user leaves a field, and clear the error while typing */
GK.watch = function (input, tests) {
  input.addEventListener("blur", function () { GK.checkField(input, tests); });
  input.addEventListener("input", function () {
    if (input.classList.contains("is-invalid")) { GK.checkField(input, tests); }
  });
};

/* Message line at the top of a form (success = green, otherwise red) */
GK.formMessage = function (el, text, ok) {
  el.textContent = text;
  el.classList.toggle("is-success", !!ok);
};

/* ---------- password hashing (demo only) ----------
   Passwords are never stored as plain text. The SHA-256 hash of the password
   is kept in localStorage instead. A real site would hash on a server. */
GK.hashPassword = function (text) {
  var data = new TextEncoder().encode("grockers-demo:" + text);
  if (window.crypto && window.crypto.subtle) {
    return window.crypto.subtle.digest("SHA-256", data).then(function (buf) {
      return "sha256:" + Array.prototype.map.call(new Uint8Array(buf), function (b) {
        return ("0" + b.toString(16)).slice(-2);
      }).join("");
    });
  }
  // fallback for very old browsers: a simple (weak) hash, still not plain text
  var h = 5381;
  for (var i = 0; i < data.length; i++) { h = ((h << 5) + h + data[i]) >>> 0; }
  return Promise.resolve("simple:" + h.toString(16));
};
