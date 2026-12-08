# End-to-End Testing of an E-Commerce Application Using Selenium

**Submitted By:**
- **Md. Ahnaf Tahmid** — ID: `2611965`
- **Fahim Mahtab** — ID: `2110764`

**Date:** December 5, 2026  
**Target Application:** [Practice Software Testing — Toolshop v5.0](https://practicesoftwaretesting.com)  
**Tech Stack:** Python 3.15.0, Selenium 4.54.0 (Selenium Manager), `pytest` 9.2.0, `pytest-html` 4.2.0, Page Object Model (POM)

---

## 1. Objective & Scope

The goal of this project is to design and execute an automated cross-browser end-to-end (E2E) Selenium test suite for an e-commerce web application covering five core user workflows:
1. **Sign-up and Login** (new customer registration, valid login, logout, and invalid-password error validation)
2. **Product Search and Filtering** (keyword search, search reset, category filtering, and price sorting)
3. **Shopping Cart** (adding multiple in-stock products, updating quantities, deleting items, and verifying recalculated totals)
4. **Checkout** (4-step checkout flow: Cart → Authentication → Billing Address → Payment & Order Confirmation)
5. **Order History** (verifying generated invoice numbers, totals, and item details under Account → Invoices)

Finally, the suite was executed across **Google Chrome**, **Mozilla Firefox**, and **Microsoft Edge** to compare execution behavior, timings, and compatibility.

---

## 2. Target Site Selection & Bangladeshi Context Rationale

### Why `practicesoftwaretesting.com` Was Selected
While evaluating common QA practice sites:
- **SauceDemo** supports login, sorting, cart, and checkout, but lacks user sign-up, keyword search, and order history.
- **DemoBlaze** supports sign-up, login, category filtering, cart, and checkout, but lacks keyword search and order history.
- **Automation Exercise** supports sign-up, login, search, filtering, cart, and checkout with invoice download, but lacks a persistent Order History list inside the user account and displays ad overlays that can intercept automated clicks.
- **Practice Software Testing (`practicesoftwaretesting.com`)** natively supports **all 5 required workflows**, including a persistent **Account → Invoices (Order History)** table and detail view, uses stable `data-test` attributes, and has no ad popups.

### Why Live Bangladeshi E-Commerce Sites Were Not Targeted
Live production Bangladeshi e-commerce platforms (e.g., Daraz, Chaldal, Rokomari, Pickaboo) were avoided for automated sign-up and checkout testing because:
1. The project specification targets *"a practice site built for testing."*
2. Production BD platforms require Bangladeshi mobile **SMS OTP verification** and use **Cloudflare/CAPTCHAs** that block automated WebDriver traffic.
3. Automated checkout tests would generate fake orders in live fulfillment databases or hit real payment gateways (bKash/Nagad/SSLCommerz).

**Bangladeshi Localization Applied:** To reflect a local customer scenario safely, the suite registers and checks out using Bangladeshi customer profile data (`Rafiq Ahmed`, `House 12, Dhanmondi Road 27`, `Dhaka`, Postal Code `1205`, Country `BD` / Bangladesh, Phone `01711000000`).

---

## 3. Framework Architecture

The project follows the **Page Object Model (POM)** pattern to keep locators and page interactions cleanly separated from test assertions:

- **`conftest.py`**: Parameterized `driver` fixture supporting `--browsers=chrome,firefox,edge` and `--headed`, fixed `1920x1080` viewport sizing, and automatic failure screenshots in `reports/screenshots/`.
- **`pages/base_page.py`**: Reusable explicit `WebDriverWait` helpers (`find_visible`, `click` with `scrollIntoView` and click-interception fallback, `type_text`, `select_by_value`).
- **`pages/auth_page.py`**: User registration (`UserProfile` / `build_bangladeshi_user`), login, logout, and login error reading.
- **`pages/catalog_page.py`**: Keyword search, reset, category checkbox filtering, sorting, and in-stock product selection.
- **`pages/cart_page.py`**: Add to cart, cart badge wait, quantity update, item deletion (with stale-element retry), and cart total assertions.
- **`pages/checkout_page.py`**: 4-step Cash on Delivery checkout (`house_number` hydration guard + two-click payment/order confirmation).
- **`pages/orders_page.py`**: Order History (`/account/invoices`) row lookup and invoice detail page validation.
- **`tests/test_ecommerce_e2e.py`**: 4 independent E2E tests covering all 5 required flows.
- **`scripts/compare_browsers.py`**: Runs `pytest` per browser, parses JUnit XML outputs (`reports/chrome.xml`, `reports/firefox.xml`, `reports/edge.xml`), and generates `reports/comparison.md` and `reports/comparison.html`.

---

## 4. Test Suite Coverage

| Test Case | Scope Covered | Key Verifications |
| :--- | :--- | :--- |
| `test_signup_and_login` | Sign-up & Login | Registers unique BD user; verifies `"Rafiq Ahmed"` in navbar; logs out; verifies `"Invalid email or password"` on bad password; re-logs in successfully. |
| `test_product_search_and_filtering` | Search & Filtering | Searches `"Pliers"` (all results match); resets search; filters by `"Hammer"` category (all results match); sorts `"price,asc"` and verifies ascending price order. |
| `test_cart_add_update_and_remove` | Cart | Adds 2 in-stock items (badge `1` → `2`); verifies titles and `price_1 + price_2` total; updates row 1 quantity to `2` (`price_1 * 2 + price_2`); removes row 2 and verifies final total `price_1 * 2`. |
| `test_checkout_and_order_history` | Checkout & Order History | Registers/logs in user, adds item, completes 4-step Cash on Delivery checkout, captures `INV-...` invoice ID, verifies row & `$` total in `/account/invoices`, and confirms invoice ID and product name on the invoice detail page. |

---

## 5. Cross-Browser Execution Results

Executed via `.venv/bin/python scripts/compare_browsers.py` on macOS (`arm64`):

### Browser Summary

| Browser | Total | Passed | Failed | Errors | Skipped | Total Time (s) | Status |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| **Google Chrome** | 4 | **4** | 0 | 0 | 0 | **40.78s** | All E2E tests passed |
| **Mozilla Firefox** | 4 | **4** | 0 | 0 | 0 | **43.62s** | All E2E tests passed |
| **Microsoft Edge** | 4 | **4** | 0 | 0 | 0 | **47.39s** | All E2E tests passed |

### Test Case Matrix

| Test Case | Chrome | Firefox | Edge |
| :--- | :--- | :--- | :--- |
| `test_signup_and_login` | **PASS** (8.84s) | **PASS** (13.87s) | **PASS** (10.01s) |
| `test_product_search_and_filtering` | **PASS** (4.51s) | **PASS** (6.17s) | **PASS** (5.54s) |
| `test_cart_add_update_and_remove` | **PASS** (8.45s) | **PASS** (11.17s) | **PASS** (10.49s) |
| `test_checkout_and_order_history` | **PASS** (18.90s) | **PASS** (12.32s) | **PASS** (21.27s) |

---

## 6. Key Findings & Technical Challenges Solved

1. **Cross-Browser Consistency & Performance (Chrome vs. Firefox vs. Edge):**
   - All three browsers—**Google Chrome**, **Mozilla Firefox** (`geckodriver`), and **Microsoft Edge** (`msedgedriver`)—achieved a **100% pass rate (12/12 test runs passed)** with identical functional outcomes across all five e-commerce workflows.
   - **Execution Speed Comparison:** **Chrome** was fastest overall at **40.78s**, followed by **Firefox** at **43.62s** (+2.84s), and **Edge** at **47.39s** (+6.61s).
   - **Per-Test Behavior:** Chrome led on `test_signup_and_login` (`8.84s`), `test_product_search_and_filtering` (`4.51s`), and `test_cart_add_update_and_remove` (`8.45s`), while Firefox was notably fastest on `test_checkout_and_order_history` (`12.32s` vs. `18.90s` on Chrome and `21.27s` on Edge).
   - **Firefox Setup Finding:** Before Mozilla Firefox was installed in `/Applications`, Selenium Manager's cached binary failed session startup (`WebDriverException: status 1` / `Could not find profile folder`); once `/Applications/Firefox.app` was installed, `geckodriver` launched and passed all 4 E2E tests cleanly.

2. **Asynchronous Angular Hydration Race on Checkout Step 3 (`house_number`):**
   - Toolshop v5.0 fetches the user's saved profile asynchronously (`GET /users/me`) after entering Billing Address (Step 3) and leaves `house_number` blank. Filling `house_number` before the async patch arrived caused Angular to overwrite the field back to empty, keeping `Proceed to checkout` (`proceed-3`) disabled. Waiting for `street` to populate before typing `house_number` resolved this across Chrome, Firefox, and Edge.

3. **Two-Step Payment Confirmation & Layout Reflow:**
   - On Checkout Step 4, clicking `Confirm` (`[data-test="finish"]`) once submits payment and displays `"Payment was successful"`, shifting the button downward; a second click creates the invoice. Adding an explicit wait for the success banner plus a bounded retry if `#order-confirmation` has not yet appeared stabilized checkout across all three browsers.

4. **Async Loading State on Invoice Details (`/account/invoices/{id}`):**
   - Immediately upon navigating to an invoice detail URL, Angular briefly renders `"This invoice doesn't exist."` before the API response populates `[data-test="invoice-number"]`. Waiting explicitly for a non-empty `[data-test="invoice-number"]` input value eliminated false failures.

5. **Edge `StaleElementReferenceException` in Cart Deletion & Responsive Viewport Sizing:**
   - After updating item quantity in Edge, Angular re-rendered the cart `<tbody>`, causing a cached row delete element reference to go stale. Re-querying via a fresh CSS `nth-of-type` locator with a stale-element retry fixed the issue.
   - In default `800x600` headless mode, Bootstrap collapsed the top navbar (`nav-cart`) into a mobile menu; enforcing `1920x1080` across all browser drivers ensured consistent desktop layout testing.

---

## 7. Conclusion

The Selenium Page Object Model (POM) framework successfully verified all five end-to-end e-commerce workflows—**Sign-up & Login**, **Product Search & Filtering**, **Cart Management**, **Multi-step Checkout**, and **Order History (Invoices)**—achieving **4/4 passing tests on Google Chrome (40.78s), 4/4 on Mozilla Firefox (43.62s), and 4/4 on Microsoft Edge (47.39s)** (**12/12 total pass**), demonstrating complete cross-browser functional compatibility across Chromium and Gecko engines.
