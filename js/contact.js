/* ==========================================================
   contact.js - validation of the contact (inquiry) form
   Rules: name 2-50 letters, valid e-mail, message 10-500 characters.
   Needs validation.js (GK helpers).
   ========================================================== */
var form = document.getElementById("contactForm");
var nameIn = document.getElementById("name");
var emailIn = document.getElementById("email");
var msgIn = document.getElementById("message");
var counter = document.getElementById("message-count");
var statusBox = document.getElementById("formMsg");

var MSG_MIN = 10, MSG_MAX = 500;

var nameTests = [
  [GK.rules.required, "Please enter your full name."],
  [function (v) { return v.trim().length >= 2; }, "Your name must have at least 2 characters."],
  [function (v) { return v.trim().length <= 50; }, "Your name must have at most 50 characters."],
  [GK.rules.personName, "Use letters only in your name (spaces, dots and hyphens are fine)."]
];
var emailTests = [
  [GK.rules.required, "Please enter your e-mail address."],
  [GK.rules.email, "Enter a valid e-mail address, for example name@example.com."]
];
var msgTests = [
  [GK.rules.required, "Please write your message."],
  [function (v) { return v.trim().length >= MSG_MIN; }, "Your message is too short. Please write at least " + MSG_MIN + " characters."],
  [function (v) { return v.length <= MSG_MAX; }, "Your message is too long. The limit is " + MSG_MAX + " characters."]
];

GK.watch(nameIn, nameTests);
GK.watch(emailIn, emailTests);
GK.watch(msgIn, msgTests);

/* live character counter */
function updateCounter() { counter.textContent = msgIn.value.length + " / " + MSG_MAX + " characters"; }
msgIn.addEventListener("input", updateCounter);
updateCounter();

form.addEventListener("submit", function (e) {
  e.preventDefault();                       // we check first; nothing is sent to a server
  var okName = GK.checkField(nameIn, nameTests);
  var okEmail = GK.checkField(emailIn, emailTests);
  var okMsg = GK.checkField(msgIn, msgTests);
  if (!(okName && okEmail && okMsg)) {
    GK.formMessage(statusBox, "Please fix the highlighted fields and try again.", false);
    form.querySelector(".is-invalid").focus();   // keyboard users land on the first problem
    return;
  }
  GK.formMessage(statusBox, "Thank you, " + nameIn.value.trim() + "! Your message was received (demo: it is not sent anywhere).", true);
  form.reset();
  updateCounter();
});
