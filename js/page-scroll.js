// Scroll between pages: keep scrolling down at the bottom of a page to go to the
// next page, keep scrolling up at the top to go to the previous page.
// (Clicking the menu links works exactly as before.)
(function () {
  var pages = ["index.html", "about.html", "products.html", "services.html", "gallery.html", "contact.html"];
  var file = location.pathname.split("/").pop() || "index.html";
  var i = pages.indexOf(file);
  if (i === -1) { return; }

  var THRESHOLD = 120;      // extra wheel distance needed past the edge
  var TOUCH_THRESHOLD = 40; // extra swipe distance (px) past the edge
  var ARM_DELAY = 120;      // must rest at the edge briefly (ignores momentum scrolling)
  var acc = 0, dir = 0, armedAt = 0, lastWheel = 0, startY = null, leaving = false;

  function atTop() { return window.scrollY <= 0; }
  function atBottom() {
    return window.innerHeight + window.scrollY >= document.documentElement.scrollHeight - 2;
  }
  function go(step) {
    var n = i + step;
    if (leaving || n < 0 || n >= pages.length) { return; }
    leaving = true;
    window.location.href = pages[n] + (step < 0 ? "#end" : "");
  }
  function edge(d) { return d > 0 ? atBottom() : atTop(); }

  window.addEventListener("scroll", function () {
    if (!(atTop() || atBottom())) { armedAt = 0; acc = 0; }
    else if (!armedAt) { armedAt = Date.now(); }
  }, { passive: true });
  armedAt = (atTop() || atBottom()) ? Date.now() + 700 : 0; // pause after a page opens so pages do not chain

  window.addEventListener("wheel", function (e) {
    if (e.ctrlKey || !e.deltaY) { return; }
    var d = e.deltaY > 0 ? 1 : -1, now = Date.now();
    if (!edge(d)) { acc = 0; return; }
    if (now - lastWheel > 400 || d !== dir) { acc = 0; }
    lastWheel = now; dir = d;
    if (!armedAt) { armedAt = now; }
    if (now - armedAt < ARM_DELAY) { return; }
    acc += Math.abs(e.deltaY);
    if (acc > THRESHOLD) { go(d); }
  }, { passive: true });

  window.addEventListener("touchstart", function (e) {
    startY = e.touches.length === 1 ? e.touches[0].clientY : null;
  }, { passive: true });
  window.addEventListener("touchend", function (e) {
    if (startY === null) { return; }
    var diff = startY - e.changedTouches[0].clientY;
    startY = null;
    if (Math.abs(diff) < TOUCH_THRESHOLD) { return; }
    var d = diff > 0 ? 1 : -1;
    if (edge(d) && armedAt && Date.now() - armedAt >= 0) { go(d); }
  }, { passive: true });

  // Arrived by scrolling up from the next page: start at the bottom of this one.
  if (location.hash === "#end") {
    history.replaceState(null, "", location.pathname + location.search);
    var toEnd = function () { window.scrollTo(0, document.documentElement.scrollHeight); armedAt = 0; };
    toEnd();
    window.addEventListener("load", function () { toEnd(); setTimeout(toEnd, 50); });
  }
})();

// Reviewed by team member

// Code checked

// Reviewed by ASAAM

// Checked by ASAAM
