/* ==========================================================
   login.js - login form (simulated, browser only)
   1. show/hide password button
   2. checks the e-mail and the password hash against the users
      saved by signup.js in localStorage
   ========================================================== */
var pw = document.getElementById("password");
var showBtn = document.getElementById("togglePassword");
var form = document.getElementById("loginForm");
var emailIn = document.getElementById("email");
var msg = document.getElementById("formMsg");

var emailTests = [
  [GK.rules.required, "Please enter your e-mail address."],
  [GK.rules.email, "Enter a valid e-mail address, for example name@example.com."]
];
var pwTests = [[GK.rules.required, "Please enter your password."]];

GK.watch(emailIn, emailTests);
GK.watch(pw, pwTests);

/* Show/hide password */
showBtn.addEventListener("click", function () {
  var hidden = pw.type === "password";
  pw.type = hidden ? "text" : "password";
  showBtn.textContent = hidden ? "Hide" : "Show";
  showBtn.setAttribute("aria-pressed", String(hidden));
});

form.addEventListener("submit", function (e) {
  e.preventDefault();
  var okE = GK.checkField(emailIn, emailTests), okP = GK.checkField(pw, pwTests);
  if (!(okE && okP)) { GK.formMessage(msg, "Please fix the highlighted fields and try again.", false); return; }

  var email = emailIn.value.trim().toLowerCase();
  GK.hashPassword(pw.value).then(function (hash) {
    var user = GK.load("grockers_users", []).filter(function (u) {
      return u.email === email && u.password === hash;
    })[0];
    if (!user) {
      GK.formMessage(msg, "Wrong email or password. New user? Please register first.", false);
      return;
    }
    try { localStorage.setItem("grockers_currentUser", email); } catch (err) {}
    location.href = "index.html";
  });
});
