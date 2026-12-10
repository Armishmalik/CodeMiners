/* ==========================================================
   signup.js - registration form (simulated, browser only)
   Rules: name 2-50 letters, valid e-mail not used before, optional
   Pakistani phone number, password of 8+ characters with a letter and
   a digit, and a matching confirmation. The account is saved in
   localStorage with a hashed password (see GK.hashPassword).
   ========================================================== */
var form = document.getElementById("signupForm");
var nameIn = document.getElementById("fullname");
var emailIn = document.getElementById("email");
var phoneIn = document.getElementById("phone");
var pwIn = document.getElementById("password");
var pw2In = document.getElementById("confirm-password");
var statusBox = document.getElementById("formMsg");

var USERS_KEY = "grockers_users";

var nameTests = [
  [GK.rules.required, "Please enter your full name."],
  [function (v) { return v.trim().length >= 2; }, "Your name must have at least 2 characters."],
  [function (v) { return v.trim().length <= 50; }, "Your name must have at most 50 characters."],
  [GK.rules.personName, "Use letters only in your name (spaces, dots and hyphens are fine)."]
];
var emailTests = [
  [GK.rules.required, "Please enter your e-mail address."],
  [GK.rules.email, "Enter a valid e-mail address, for example name@example.com."],
  [function (v) {
    return !GK.load(USERS_KEY, []).some(function (u) { return u.email === v.trim().toLowerCase(); });
  }, "This e-mail is already registered. Please log in instead."]
];
var phoneTests = [   // optional field: empty is fine
  [function (v) { return v.trim() === "" || GK.rules.phone(v); }, "Enter a Pakistani mobile number such as 0300-1234567."]
];
var pwTests = [
  [GK.rules.required, "Please create a password."],
  [function (v) { return v.length >= 8; }, "Your password must have at least 8 characters."],
  [function (v) { return v.length <= 64; }, "Your password must have at most 64 characters."],
  [GK.rules.letterAndDigit, "Your password needs at least one letter and one number."]
];
var pw2Tests = [
  [GK.rules.required, "Please type your password again."],
  [function (v) { return v === pwIn.value; }, "The two passwords do not match."]
];

GK.watch(nameIn, nameTests);
GK.watch(emailIn, emailTests);
GK.watch(phoneIn, phoneTests);
GK.watch(pwIn, pwTests);
GK.watch(pw2In, pw2Tests);
pwIn.addEventListener("input", function () { if (pw2In.value) { GK.checkField(pw2In, pw2Tests); } });

form.addEventListener("submit", function (e) {
  e.preventDefault();
  var results = [
    GK.checkField(nameIn, nameTests), GK.checkField(emailIn, emailTests),
    GK.checkField(phoneIn, phoneTests), GK.checkField(pwIn, pwTests), GK.checkField(pw2In, pw2Tests)
  ];
  if (results.indexOf(false) !== -1) {
    GK.formMessage(statusBox, "Please fix the highlighted fields and try again.", false);
    form.querySelector(".is-invalid").focus();
    return;
  }
  GK.hashPassword(pwIn.value).then(function (hash) {
    var users = GK.load(USERS_KEY, []);
    users.push({ name: nameIn.value.trim(), email: emailIn.value.trim().toLowerCase(),
                 phone: phoneIn.value.trim(), password: hash });   // hash, never the real password
    if (!GK.save(USERS_KEY, users)) {
      GK.formMessage(statusBox, "Your browser blocked saving the account. Please allow site data and retry.", false);
      return;
    }
    form.reset();
    GK.formMessage(statusBox, "Account created! You can now log in.", true);
    statusBox.appendChild(document.createTextNode(" "));
    var link = document.createElement("a");
    link.href = "login.html"; link.textContent = "Go to Login";
    statusBox.appendChild(link);
  });
});
