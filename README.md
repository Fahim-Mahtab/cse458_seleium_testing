# E-Commerce End-to-End Selenium Test Suite

Automated cross-browser end-to-end (E2E) Selenium suite using Python, `pytest`, and the Page Object Model (POM) against **Practice Software Testing (Toolshop)** (`https://practicesoftwaretesting.com`).

## Why This Target & Bangladeshi Test Data
- **Target site:** `https://practicesoftwaretesting.com` is purpose-built for QA automation and covers all 5 required flows—**Sign-up & Login**, **Search & Filtering**, **Cart**, **Checkout**, and **Order History (Invoices)**—without Google Ad popups or anti-bot blocks.
- **Why not a live Bangladeshi e-commerce store:** Production BD sites (e.g., Daraz, Chaldal, Rokomari) use mobile SMS OTPs, Cloudflare/CAPTCHAs, and live payment gateways (bKash/Nagad/SSLCommerz), and automated sign-ups/checkouts would inject fake orders into a live store. Instead, this suite uses **realistic Bangladeshi customer profile data** (`Dhaka`, `Dhanmondi Road 27`, `BD`, `+880` phone format) on the dedicated QA sandbox.

## Scope Covered
1. **Sign-up & Login (`test_signup_and_login`)**: Registers a unique Bangladeshi user, logs in, logs out, verifies invalid-password error handling, and logs back in.
2. **Product Search & Filtering (`test_product_search_and_filtering`)**: Searches by keyword (`Pliers`), resets, filters by category (`Hammer`), and sorts by price ascending.
3. **Cart (`test_cart_add_update_and_remove`)**: Adds 2 in-stock products, verifies line items and initial total, updates quantity, removes an item, and verifies recalculated totals.
4. **Checkout & Order History (`test_checkout_and_order_history`)**: Completes the 4-step Cash on Delivery checkout flow, captures the generated `INV-...` number, verifies it on `/account/invoices`, and checks the invoice detail view.

## Setup
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

> Selenium 4's built-in **Selenium Manager** automatically resolves drivers for Chrome, Firefox, and Edge.

## Run All 3 Browsers & Compare Results
```bash
python scripts/compare_browsers.py
```

Run with visible browser windows (recommended for live demos):
```bash
python scripts/compare_browsers.py --headed
```

Run a single browser directly with `pytest`:
```bash
pytest --browsers=chrome
```

Generated outputs in `reports/`:
- `reports/comparison.md` & `reports/comparison.html` — side-by-side pass/fail and timing matrix across Chrome, Firefox, and Edge
- `reports/chrome.html`, `reports/firefox.html`, `reports/edge.html` — detailed per-browser HTML test reports
- `reports/screenshots/` — automatic failure screenshots
