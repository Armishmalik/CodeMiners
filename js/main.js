/* ==========================================================
   main.js - features shared by every page
   1. cart count badge in the navigation bar
   2. "Add to Cart" buttons (home and products pages)
   3. wishlist heart buttons
   4. Login / Logout link in the navigation bar
   ========================================================== */
window.GK = window.GK || {};

/* safe localStorage helpers (a broken or full storage must never stop the page) */
GK.load = function (key, fallback) {
  try { var v = JSON.parse(localStorage.getItem(key)); return v === null ? fallback : v; }
  catch (err) { return fallback; }
};
GK.save = function (key, value) {
  try { localStorage.setItem(key, JSON.stringify(value)); return true; }
  catch (err) { return false; }
};

var CART_KEY = "grockers_cart";        // [{name, weight, price, qty}]
var USER_KEY = "grockers_currentUser"; // e-mail of the logged-in user

GK.getCart = function () {
  var c = GK.load(CART_KEY, []);
  return Array.isArray(c) ? c : [];
};
GK.saveCart = function (cart) { GK.save(CART_KEY, cart); GK.updateBadge(); };
GK.cartCount = function () {
  return GK.getCart().reduce(function (sum, it) { return sum + it.qty; }, 0);
};
GK.updateBadge = function () {
  var badge = document.getElementById("cart-count");
  if (badge) { badge.textContent = GK.cartCount(); }
};

/* small message that appears at the bottom of the screen */
GK.toast = function (text) {
  var t = document.getElementById("toast");
  if (!t) {
    t = document.createElement("p");
    t.id = "toast"; t.className = "toast";
    t.setAttribute("role", "status");
    document.body.appendChild(t);
  }
  t.textContent = text;
  t.classList.add("is-shown");
  clearTimeout(GK._toastTimer);
  GK._toastTimer = setTimeout(function () { t.classList.remove("is-shown"); }, 2200);
};

/* read the sale price of a product card: remove the struck-through old price,
   then take the number that is left ("Rs. 1,250" -> 1250) */
GK.cardPrice = function (card) {
  var p = card.querySelector(".price").cloneNode(true);
  var old = p.querySelector("s");
  if (old) { old.remove(); }
  var m = p.textContent.match(/[\d,]+(?:\.\d+)?/);
  return m ? parseFloat(m[0].replace(/,/g, "")) : 0;
};

GK.addToCart = function (card) {
  var name = card.querySelector("h3").textContent.trim();
  var weight = card.querySelector(".weight") ? card.querySelector(".weight").textContent.trim() : "";
  var price = GK.cardPrice(card);
  var cart = GK.getCart();
  var found = cart.filter(function (it) { return it.name === name && it.weight === weight; })[0];
  if (found) { found.qty = Math.min(found.qty + 1, 99); }      // maximum 99 of one item
  else { cart.push({ name: name, weight: weight, price: price, qty: 1 }); }
  GK.saveCart(cart);
  GK.toast(name + " added to your cart");
};

/* one click listener for all product buttons (event delegation) */
document.addEventListener("click", function (e) {
  var add = e.target.closest(".product-card .btn-primary");
  if (add) { GK.addToCart(add.closest(".product-card")); return; }
  var wish = e.target.closest(".wish");
  if (wish) {
    var on = wish.getAttribute("aria-pressed") !== "true";
    wish.setAttribute("aria-pressed", String(on));
    wish.textContent = on ? "\u2665" : "\u2661";   // filled / empty heart
    wish.classList.toggle("is-on", on);
  }
});

/* turn "Login" into "Logout" when somebody is logged in */
(function () {
  var link = document.querySelector(".login-btn");
  var user = null;
  try { user = localStorage.getItem(USER_KEY); } catch (err) {}
  if (link && user) {
    link.textContent = "Logout";
    link.setAttribute("title", "Logged in as " + user);
    link.addEventListener("click", function (e) {
      e.preventDefault();
      try { localStorage.removeItem(USER_KEY); } catch (err) {}
      location.href = "index.html";
    });
  }
})();

GK.updateBadge();
