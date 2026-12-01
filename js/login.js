// Show/hide password
var pw = document.getElementById("password");
var showBtn = document.getElementById("togglePassword");
showBtn.addEventListener("click", function () {
  var hidden = pw.type === "password";
  pw.type = hidden ? "text" : "password";
  showBtn.textContent = hidden ? "Hide" : "Show";
  showBtn.setAttribute("aria-pressed", String(hidden));
});

// Login check against users saved in localStorage
var form = document.getElementById("loginForm");
var msg = document.getElementById("formMsg");
form.addEventListener("submit", function (e) {
  e.preventDefault();
  var email = document.getElementById("email").value.trim().toLowerCase();
  var users = [];
  try { users = JSON.parse(localStorage.getItem("grockers_users") || "[]"); } catch (err) {}
  var user = users.find(function (u) { return u.email === email && u.password === pw.value; });
  if (!user) { msg.textContent = "Wrong email or password. New user? Please register first."; return; }
  localStorage.setItem("grockers_currentUser", email);
  location.href = "index.html";
});

// Reviewed by team member

// Code checked

// Reviewed by ASAAM

// Checked by ASAAM
