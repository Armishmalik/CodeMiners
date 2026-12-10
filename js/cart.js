/* ==========================================================
   cart.js - shopping cart page
   Reads the cart saved by main.js, shows it in a table, lets the
   user change quantities, remove items, choose delivery and
   confirm the order (simulated: nothing is sent to a server).
   ========================================================== */
var DELIVERY = { standard: 150, express: 300, pickup: 0 };   // same values as services.html
var DELIVERY_KEY = "grockers_delivery";
var root = document.getElementById("cart-root");

function money(n) { return "Rs. " + n.toLocaleString("en-US"); }

function el(tag, cls, text) {
  var e = document.createElement(tag);
  if (cls) { e.className = cls; }
  if (text !== undefined) { e.textContent = text; }   // textContent: never inserts HTML
  return e;
}

function qtyButton(label, symbol, handler) {
  var b = el("button", "qty-btn", symbol);
  b.type = "button";
  b.setAttribute("aria-label", label);
  b.addEventListener("click", handler);
  return b;
}

function render(message) {
  var cart = GK.getCart();
  root.textContent = "";

  if (message) { root.appendChild(el("p", "cart-message", message)); }

  if (cart.length === 0) {
    var empty = el("div", "cart-empty");
    empty.appendChild(el("p", "", "Your cart is empty."));
    var go = el("a", "btn btn-primary", "Start Shopping");
    go.href = "products.html";
    empty.appendChild(go);
    root.appendChild(empty);
    return;
  }

  var wrap = el("div", "table-wrap");
  var table = el("table", "price-table");
  table.appendChild(el("caption", "visually-hidden", "Items currently in your cart"));

  var head = el("thead"), hr = el("tr");
  ["Item", "Qty", "Unit Price", "Subtotal", "Remove"].forEach(function (h, i) {
    var th = el("th", i > 0 ? "num" : "", h);
    th.scope = "col";
    hr.appendChild(th);
  });
  head.appendChild(hr); table.appendChild(head);

  var body = el("tbody"), subtotal = 0;
  cart.forEach(function (it, i) {
    var tr = el("tr");
    tr.appendChild(el("td", "", it.name + (it.weight ? " (" + it.weight + ")" : "")));

    var qtyCell = el("td", "num");
    var box = el("span", "qty-box");
    box.appendChild(qtyButton("Decrease quantity of " + it.name, "\u2212", function () {
      if (it.qty > 1) { it.qty--; GK.saveCart(cart); render(); }
    }));
    box.appendChild(el("span", "qty-num", String(it.qty)));
    box.appendChild(qtyButton("Increase quantity of " + it.name, "+", function () {
      if (it.qty < 99) { it.qty++; GK.saveCart(cart); render(); }
    }));
    qtyCell.appendChild(box); tr.appendChild(qtyCell);

    tr.appendChild(el("td", "num", money(it.price)));
    tr.appendChild(el("td", "num", money(it.price * it.qty)));

    var rmCell = el("td", "num");
    var rm = el("button", "btn btn-outline btn-small", "Remove");
    rm.type = "button";
    rm.setAttribute("aria-label", "Remove " + it.name + " from cart");
    rm.addEventListener("click", function () { cart.splice(i, 1); GK.saveCart(cart); render(); });
    rmCell.appendChild(rm); tr.appendChild(rmCell);

    body.appendChild(tr);
    subtotal += it.price * it.qty;
  });
  table.appendChild(body);

  /* delivery choice + totals */
  var chosen = GK.load(DELIVERY_KEY, "standard");
  if (!(chosen in DELIVERY)) { chosen = "standard"; }
  var delivery = DELIVERY[chosen];

  var foot = el("tfoot");
  function totalRow(label, value, id) {
    var tr = el("tr"), th = el("th", "", label);
    th.scope = "row"; th.colSpan = 3;
    var td = el("td", "num", value); td.id = id;
    td.colSpan = 2;
    tr.appendChild(th); tr.appendChild(td); foot.appendChild(tr);
  }
  totalRow("Subtotal", money(subtotal), "sum-subtotal");
  totalRow("Delivery", money(delivery), "sum-delivery");
  totalRow("Total", money(subtotal + delivery), "sum-total");
  table.appendChild(foot);
  wrap.appendChild(table); root.appendChild(wrap);

  var row = el("div", "delivery-row");
  var label = el("label", "", "Delivery option");
  label.htmlFor = "delivery";
  var sel = el("select"); sel.id = "delivery"; sel.name = "delivery";
  [["standard", "Standard (within 24 hours) - Rs. 150"],
   ["express", "Express (within 3 hours) - Rs. 300"],
   ["pickup", "Store pickup (ready in 1 hour) - Free"]].forEach(function (o) {
    var op = el("option", "", o[1]); op.value = o[0]; op.selected = o[0] === chosen; sel.appendChild(op);
  });
  sel.addEventListener("change", function () { GK.save(DELIVERY_KEY, sel.value); render(); });
  row.appendChild(label); row.appendChild(sel); root.appendChild(row);

  var actions = el("p", "cart-actions");
  var cont = el("a", "btn btn-outline", "Continue Shopping"); cont.href = "products.html";
  var clear = el("button", "btn btn-outline", "Clear Cart"); clear.type = "button";
  clear.addEventListener("click", function () { GK.saveCart([]); render("Your cart was cleared."); });
  var confirm = el("button", "btn btn-primary", "Confirm Order"); confirm.type = "button"; confirm.id = "confirm-order";
  confirm.addEventListener("click", function () { confirmOrder(subtotal + delivery); });
  actions.appendChild(cont); actions.appendChild(clear); actions.appendChild(confirm);
  root.appendChild(actions);
}

/* the user must be logged in to confirm (simulated login from login.js) */
function confirmOrder(total) {
  var user = null;
  try { user = localStorage.getItem("grockers_currentUser"); } catch (err) {}
  if (!user) {
    render("Please log in before confirming your order. New here? Register first.");
    var link = el("a", "btn btn-primary", "Go to Login"); link.href = "login.html";
    root.firstChild.appendChild(document.createTextNode(" "));
    root.firstChild.appendChild(link);
    return;
  }
  var id = "GK-" + String(Date.now()).slice(-6);
  GK.saveCart([]);
  render("Thank you! Order " + id + " for " + money(total) + " is confirmed (demo only - no real order is sent).");
}

render();
