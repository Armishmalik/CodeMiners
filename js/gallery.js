// Gallery: category filter + lightbox with previous/next, keyboard and swipe
var box = document.getElementById("lightbox");
var lbImg = document.getElementById("lbImage");
var lbCap = document.getElementById("lbCaption");
var lbCount = document.getElementById("lbCount");
var items = Array.prototype.slice.call(document.querySelectorAll(".g-item"));
var chips = document.querySelectorAll(".chip");
var current = 0;

function visibleItems() { return items.filter(function (f) { return !f.hidden; }); }

function show(i) {
  var list = visibleItems();
  if (!list.length) { return; }
  current = (i + list.length) % list.length;
  var fig = list[current];
  var img = fig.querySelector("img");
  lbImg.src = img.src;
  lbImg.alt = img.alt;
  lbCap.textContent = fig.querySelector("figcaption").textContent;
  lbCount.textContent = (current + 1) + " / " + list.length;
}

items.forEach(function (fig) {
  fig.querySelector(".thumb").addEventListener("click", function () {
    show(visibleItems().indexOf(fig));
    box.showModal();
  });
});

chips.forEach(function (chip) {
  chip.addEventListener("click", function () {
    var f = chip.getAttribute("data-filter");
    chips.forEach(function (c) {
      var on = c === chip;
      c.classList.toggle("is-on", on);
      c.setAttribute("aria-pressed", on);
    });
    document.querySelector(".gallery-grid").classList.toggle("is-filtered", f !== "all");
    items.forEach(function (fig) {
      fig.hidden = !(f === "all" || fig.getAttribute("data-cat") === f);
    });
  });
});

document.getElementById("lbClose").addEventListener("click", function () { box.close(); });
document.getElementById("lbPrev").addEventListener("click", function () { show(current - 1); });
document.getElementById("lbNext").addEventListener("click", function () { show(current + 1); });
box.addEventListener("click", function (e) { if (e.target === box) { box.close(); } });
box.addEventListener("keydown", function (e) {
  if (e.key === "ArrowLeft") { show(current - 1); }
  if (e.key === "ArrowRight") { show(current + 1); }
});
var startX = null;
box.addEventListener("touchstart", function (e) { startX = e.touches[0].clientX; }, { passive: true });
box.addEventListener("touchend", function (e) {
  if (startX === null) { return; }
  var dx = e.changedTouches[0].clientX - startX;
  if (Math.abs(dx) > 50) { show(current + (dx < 0 ? 1 : -1)); }
  startX = null;
});
