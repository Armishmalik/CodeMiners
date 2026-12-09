# Grockers Online Shopping Store

Website for the CSC-114 Introduction to ICT course project (Bahria University, Islamabad, Fall 2026).
Group: **Code Miners**. Instructor: Ms. Nadia Kalsoom.

## Purpose
Grockers is a local online grocery store. The website lets customers read about the store, browse 50 products,
search and filter them, fill a cart, register, log in and send a message. It is a front-end project: there is no
server or database, so accounts and carts are saved only in the visitor's browser (`localStorage`).

## Pages
`index.html` Home · `about.html` About Us · `products.html` Products · `services.html` Services ·
`gallery.html` Gallery · `contact.html` Contact Us · `cart.html` Cart · `login.html` Login · `signup.html` Sign-Up

## How to run
1. Download or clone this repository.
2. Open `index.html` in a browser, **or** run `python3 -m http.server` in this folder and open http://localhost:8000
3. Live site (GitHub Pages): https://armishmalik.github.io/CodeMiners/

## Folder structure
```
index.html ... signup.html   the nine pages
style.css                    one external style sheet (CSS variables, Flexbox, Grid, media queries)
js/                          main.js, validation.js, contact.js, signup.js, login.js, cart.js, products.js, gallery.js, page-scroll.js
images/                      photos (JPG) and illustrations (SVG)
tools/                       validate_site.py (HTML/CSS checks), run_tests.py (39 automated test cases)
```
  
## Checks and tests
```
python3 tools/validate_site.py     # HTML and CSS rule checks for all pages
python3 tools/run_tests.py         # needs Python + Playwright (pip install playwright && playwright install chromium)
```

## Team
| Member | ID | Role |
|---|---|---|
| Ghulam Qadir | 01-134262-147 | HTML developer and basic CSS |
| Asaam Abdullah | 01-134262-106 | Report writer and designer |
| Armish Malik | 01-134262-020 | Responsive CSS, JavaScript and GitHub |

Repository: https://github.com/Armishmalik/CodeMiners.git
