// Products page: price filter, sort, grid/list view and ?q= search
(function () {
  var cards = Array.prototype.slice.call(document.querySelectorAll(".product-card"));
  var blocks = Array.prototype.slice.call(document.querySelectorAll(".category-block"));
  var showing = document.querySelector(".showing");
  var sortSel = document.getElementById("sort");
  var radios = document.querySelectorAll('input[name="price"]');
  var viewBtns = document.querySelectorAll(".view-btn");
  var empty = document.getElementById("no-results");
  var total = cards.length;

  var ranges = {
    all: [0, Infinity],
    "under-100": [0, 99.99],
    "100-500": [100, 500],
    "500-1000": [500.01, 1000],
    "above-1000": [1000.01, Infinity]
  };

  cards.forEach(function (c, i) {
    var txt = c.querySelector(".price").textContent;
    var nums = txt.match(/[\d,]+(?:\.\d+)?/g) || ["0"];
    c._price = parseFloat(nums[nums.length - 1].replace(/,/g, ""));   // sale price is the last number
    c._name = c.querySelector("h3").textContent.trim().toLowerCase();
    c._rating = parseFloat((c.querySelector(".rating-num") || { textContent: "0" }).textContent.replace(/[()]/g, "")) || 0;
    c._pos = i;
  });

  var params = new URLSearchParams(window.location.search);
  var query = (params.get("q") || "").trim().toLowerCase();
  var searchBox = document.getElementById("search-input");
  if (searchBox && query) { searchBox.value = params.get("q"); }

  function currentRange() {
    var v = "all";
    radios.forEach(function (r) { if (r.checked) { v = r.value; } });
    return ranges[v] || ranges.all;
  }

  function sortCards() {
    var mode = sortSel.selectedIndex;
    blocks.forEach(function (b) {
      var list = b.querySelector(".product-grid");
      var items = Array.prototype.slice.call(list.children);
      items.sort(function (a, b2) {
        if (mode === 1) { return a._price - b2._price; }
        if (mode === 2) { return b2._price - a._price; }
        if (mode === 3) { return a._name.localeCompare(b2._name); }
        return b2._rating - a._rating || a._pos - b2._pos;   // popularity = rating
      });
      items.forEach(function (li) { list.appendChild(li); });
    });
  }

  function apply() {
    var r = currentRange(), shown = 0;
    cards.forEach(function (c) {
      var ok = c._price >= r[0] && c._price <= r[1] && (!query || c._name.indexOf(query) !== -1);
      c.hidden = !ok;
      if (ok) { shown++; }
    });
    blocks.forEach(function (b) {
      b.hidden = !b.querySelector(".product-card:not([hidden])");
    });
    showing.textContent = shown === total ? "Showing all " + total + " products"
      : "Showing " + shown + " of " + total + " products";
    if (empty) { empty.hidden = shown !== 0; }
  }

  radios.forEach(function (r) { r.addEventListener("change", apply); });
  sortSel.addEventListener("change", function () { sortCards(); apply(); });

  var clear = document.getElementById("clear-filter");
  if (clear) {
    clear.addEventListener("click", function () {
      radios.forEach(function (r) { r.checked = r.value === "all"; });
      query = "";
      if (searchBox) { searchBox.value = ""; }
      apply();
    });
  }

  var grid = document.querySelector(".catalog-main");
  viewBtns.forEach(function (btn, i) {
    btn.addEventListener("click", function () {
      viewBtns.forEach(function (b) { b.classList.toggle("is-on", b === btn); b.setAttribute("aria-pressed", b === btn); });
      grid.classList.toggle("list-view", i === 1);
    });
  });

  sortCards();
  apply();
})();

// Reviewed by team member

// Code checked

// Reviewed by ASAAM

// Checked by ASAAM
