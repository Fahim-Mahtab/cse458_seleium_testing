# Final Project & Viva Preparation Document: Cross-Browser E-Commerce Testing with Selenium

**Submitted By:**
- **Md. Ahnaf Tahmid** — ID: `2611965`
- **Fahim Mahtab** — ID: `2110764`

**Date:** December 5, 2026  
**Target Application:** [Practice Software Testing — Toolshop v5.0](https://practicesoftwaretesting.com)  
**Tools & Versions:** Python `3.15.0`, Selenium `4.54.0` (Selenium Manager), `pytest` `9.2.0`, `pytest-html` `4.2.0`

---

## Part 1: WHY (Design Decisions & Rationale)

### 1.1 Why Automate E-Commerce Testing with Selenium?
E-commerce applications have critical multi-step user journeys (registration, search, cart calculations, checkout, and order tracking). Testing these manually across three browsers after every code change is slow and error-prone. Selenium WebDriver drives real browser engines (Chromium and Gecko) identically to verify end-to-end functional correctness and cross-browser consistency.

### 1.2 Why `practicesoftwaretesting.com` Instead of SauceDemo, DemoBlaze, or Live Bangladeshi Sites?
| Candidate Site | Sign-up & Login | Search & Filter | Cart & Checkout | Order History | Verdict |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **SauceDemo** | Login only (no sign-up) | Sort only (no search) | Yes | No | Incomplete scope |
| **DemoBlaze** | Yes | Category only (no search) | Yes | No | Incomplete scope |
| **Automation Exercise** | Yes | Yes | Yes + PDF Invoice | No persistent list | Missing Order History + ad overlays |
| **Live BD Sites (Daraz, Chaldal, etc.)** | OTP / Phone blocked | Yes | Live payment / fake orders | Yes | Violates *"practice site"* requirement; anti-bot/CAPTCHA/OTP blocks |
| **Toolshop (`practicesoftwaretesting.com`)** | **Yes** | **Yes** | **Yes** | **Yes (`/account/invoices`)** | **Covers 100% of scope cleanly** |

**How Bangladeshi Context Was Included Safely:** Instead of hitting a live Bangladeshi store with automated sign-ups and fake orders, the suite uses realistic Bangladeshi customer details (`Rafiq Ahmed`, `House 12, Dhanmondi Road 27`, `Dhaka`, Postal Code `1205`, Country `BD`, Phone `01711000000`) inside the dedicated QA sandbox.

### 1.3 Why Page Object Model (POM) + `pytest` Instead of a Single Raw Script?
- **Maintainability:** Locators and browser actions live in `pages/`, while assertions live in `tests/`. If a UI button changes, only one Page Object file needs updating.
- **Cross-Browser Matrix & Reporting:** The project requires *"Run the same suite on Chrome, Firefox and Edge, and compare the results."* `pytest` provides parametrization, isolated setup/teardown per test, JUnit XML timings, and HTML reports that `scripts/compare_browsers.py` merges into a side-by-side matrix.

### 1.4 Why Explicit `WebDriverWait` Instead of `time.sleep()`?
- `time.sleep()` adds unnecessary delay on fast runs and still fails when network or Angular rendering is slightly slower.
- `WebDriverWait` polls until the exact condition is true (element clickable, URL changed, API field populated), keeping tests both fast and reliable across all three browsers.

### 1.5 Why Dedicated `[data-test="..."]` Locators & `1920x1080` Viewport?
- `[data-test="..."]` attributes do not break when visual CSS classes or layouts change.
- In default `800x600` headless mode, Bootstrap collapses the top navbar (`nav-cart`) into a mobile hamburger menu. Enforcing `1920x1080` across Chrome, Firefox, and Edge keeps the desktop navigation consistent.

---

## Part 2: WHAT (Project Structure & Test Scope)

### 2.1 File Inventory
- **`conftest.py`**: Reads `--browsers` and `--headed`, builds Chrome/Firefox/Edge WebDrivers (`_build_driver`), creates a fresh `driver` per test, and saves failure screenshots to `reports/screenshots/`.
- **`pages/base_page.py`**: `BasePage` with `open`, `find_visible`, `find_present`, `click` (with `scrollIntoView` + JavaScript fallback), `type_text`, `select_by_value`, and `wait_for_url_contains`.
- **`pages/auth_page.py`**: `UserProfile`, `build_bangladeshi_user`, and `AuthPage` (`register`, `login`, `logout`, `get_login_error`, `get_logged_in_user_label`).
- **`pages/catalog_page.py`**: `CatalogPage` (`load_home`, `search`, `reset_search`, `filter_by_category_name`, `sort_by`, `open_in_stock_product`).
- **`pages/cart_page.py`**: `CartPage` (`add_current_product_to_cart`, `open_cart`, `update_item_quantity`, `remove_item`, `get_cart_total`).
- **`pages/checkout_page.py`**: `CheckoutPage` (`complete_cash_on_delivery_checkout`).
- **`pages/orders_page.py`**: `OrdersPage` (`open_invoices`, `get_invoice_rows_text`, `open_invoice_details`, `get_detail_invoice_number`, `get_detail_page_text`).
- **`tests/test_ecommerce_e2e.py`**: 4 independent E2E tests covering all 5 required functional areas.
- **`scripts/compare_browsers.py`**: Executes `pytest` per browser, parses `chrome.xml`, `firefox.xml`, `edge.xml`, and writes `reports/comparison.md` and `reports/comparison.html`.

### 2.2 What Each Test Verifies
1. **`test_signup_and_login` (Sign-up & Login):**
   - Registers a unique Bangladeshi user (`_unique_email` using timestamp + UUID to prevent collisions).
   - Logs in and verifies `"Rafiq Ahmed"` appears in the navbar menu.
   - Logs out, tests an invalid password (`"WrongPassword!99"`), asserts `"Invalid email or password"` appears, and logs back in with valid credentials.
2. **`test_product_search_and_filtering` (Search & Filtering):**
   - Searches `"Pliers"` and verifies every returned card contains `"pliers"`.
   - Resets search, checks the `"Hammer"` category checkbox (matched dynamically by label text via XPath), and verifies all displayed products contain `"hammer"`.
   - Sorts by `"price,asc"` (Price: Low – High) and asserts prices are sorted ascending.
3. **`test_cart_add_update_and_remove` (Cart):**
   - Selects 2 in-stock products (skipping `[data-test="out-of-stock"]` cards) and verifies the cart badge updates `1` → `2`.
   - Verifies both titles and initial total (`price_1 + price_2`).
   - Updates item 1 quantity to `2` (`Keys.ENTER`) and verifies total updates to `(price_1 * 2) + price_2`.
   - Deletes item 2 and verifies only item 1 remains with total `price_1 * 2`.
4. **`test_checkout_and_order_history` (Checkout & Order History):**
   - Registers and logs in a fresh user, adds an in-stock item, and completes the 4-step checkout (Cart → Sign-in → Billing Address → Cash on Delivery Payment).
   - Captures the generated `INV-...` invoice ID from `#order-confirmation`.
   - Opens `/account/invoices`, verifies the invoice ID and `$` total appear in the table, opens invoice details, and asserts the invoice ID and product name match.

---

## Part 3: HOW (Execution Flow & Synchronization Handling)

### 3.1 How Cross-Browser Execution Works
1. Running `.venv/bin/python scripts/compare_browsers.py` sequentially launches `pytest --browsers=chrome`, `pytest --browsers=firefox`, and `pytest --browsers=edge`.
2. **Selenium Manager** (built into Selenium `4.54.0`) automatically resolves `chromedriver`, `geckodriver`, and `msedgedriver` matching the installed browsers.
3. Each test function receives a fresh `driver` instance and tears it down with `drv.quit()` after completion so cookies/cart/auth state never leak between tests or browsers.

### 3.2 How Real-World Angular Synchronization Challenges Were Solved
1. **Checkout Step 3 (`house_number` overwrite):** Toolshop v5.0 fetches `/users/me` asynchronously after entering Billing Address and overwrites form fields once the response arrives, clearing `house_number` if filled early. Waiting for `street` to become non-empty before filling `house_number` prevented `proceed-3` from staying disabled.
2. **Checkout Step 4 (Two-step `Confirm` + layout shift):** First click on `[data-test="finish"]` submits payment and inserts `"Payment was successful"` above the button, shifting it downward; second click confirms the order. `CheckoutPage` waits for `payment-success-message` and retries the second click once if `#order-confirmation` has not appeared within 6 seconds.
3. **Invoice Details transient message:** `/account/invoices/{id}` renders `"This invoice doesn't exist."` briefly while fetching the invoice API. `OrdersPage` waits until `[data-test="invoice-number"]` holds a non-empty `value`.
4. **Edge `StaleElementReferenceException` in Cart:** Updating quantity caused Angular to re-render `<tbody>` rows in Edge right before item removal. Using a fresh `nth-of-type` CSS locator with a stale-element retry fixed the flakiness.

---

## Part 4: RESULTS — What Went Well (Good) vs. What Issues Were Found (Bad / Challenges)

### 4.1 Verified Cross-Browser Execution Matrix (`reports/comparison.md`)

| Browser | Total | Passed | Failed | Errors | Skipped | Total Time (s) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| **Google Chrome** | 4 | **4** | 0 | 0 | 0 | **40.78s** |
| **Mozilla Firefox** | 4 | **4** | 0 | 0 | 0 | **43.62s** |
| **Microsoft Edge** | 4 | **4** | 0 | 0 | 0 | **47.39s** |
| **Combined Total** | **12** | **12** | **0** | **0** | **0** | **131.79s** |

| Test Case | Chrome | Firefox | Edge |
| :--- | :--- | :--- | :--- |
| `test_signup_and_login` | **PASS** (8.84s) | **PASS** (13.87s) | **PASS** (10.01s) |
| `test_product_search_and_filtering` | **PASS** (4.51s) | **PASS** (6.17s) | **PASS** (5.54s) |
| `test_cart_add_update_and_remove` | **PASS** (8.45s) | **PASS** (11.17s) | **PASS** (10.49s) |
| `test_checkout_and_order_history` | **PASS** (18.90s) | **PASS** (12.32s) | **PASS** (21.27s) |

### 4.2 Good Findings (Strengths Observed)
1. **100% Functional Pass Rate Across All 3 Engines:** Chrome (Blink), Firefox (Gecko), and Edge (Blink) all passed **4/4 tests (12/12 total)** with zero functional defects in sign-up, login, search/filtering, cart math, checkout, or order history.
2. **Consistent UI Rendering & Calculations:** Product search matching, category filtering, ascending price sort, cart quantity subtotal math, and invoice creation produced identical outputs on all three browsers.
3. **Zero-Config Driver Management:** Selenium Manager automatically resolved all three WebDrivers cleanly once the browsers were installed.
4. **Performance Comparison Insight:**
   - **Chrome** was fastest overall (**40.78s**), leading on Sign-up/Login (`8.84s`), Search/Filter (`4.51s`), and Cart (`8.45s`).
   - **Firefox** ranked second overall (**43.62s**) and was actually fastest on Checkout & Order History (`12.32s` vs `18.90s` Chrome / `21.27s` Edge).
   - **Edge** was slowest overall (**47.39s**), mainly due to Checkout & Order History (`21.27s`), ~16% slower than Chrome on total suite time.

### 4.3 Bad Findings / Defects & Limitations Discovered
1. **Application UX/Async Bugs Caught During Automation:**
   - **Address Hydration Race (Checkout Step 3):** The app fetches user profile data asynchronously and resets `house_number` while the user/script is already viewing the form, and leaves `house_number` empty even though it was entered at registration—forcing the user to re-enter it to unlock `Proceed to checkout`.
   - **Confusing Two-Click Checkout Button:** Step 4 requires clicking `Confirm` twice on the same `[data-test="finish"]` button (once for payment, once for order confirmation) while shifting the layout.
   - **Misleading Invoice Loading Message:** `/account/invoices/{id}` flashes `"This invoice doesn't exist."` before loading real invoice data—poor UX for slow connections and a trap for naive assertions.
2. **Browser-Specific / Environment Issues:**
   - **Edge DOM Re-render Timing:** Edge threw `StaleElementReferenceException` when clicking a cached cart delete button immediately after a quantity update, requiring a fresh locator retry.
   - **Firefox Pre-Install Startup Failure:** Before installing `/Applications/Firefox.app`, Selenium Manager's cached binary failed session startup (`WebDriverException: Process unexpectedly closed with status 1` / `Could not find profile folder`), showing that Firefox requires a full local app installation on macOS for reliable `geckodriver` execution.
   - **Test Suite Scope Limitation:** Checkout testing covered **Cash on Delivery** (to avoid external/card gateway complexity), and tests run in headless mode by default unless `--headed` is passed.

---

## Part 5: Quick Faculty Viva Q&A Cheat Sheet

1. **Q: What did you test?**  
   **A:** Five end-to-end e-commerce workflows—Sign-up & Login (including negative password check), Search & Category/Price Filtering, Cart (add, quantity update, remove, total math), 4-step Checkout, and Order History (`/account/invoices`)—across Chrome, Firefox, and Edge.
2. **Q: Why did you choose `practicesoftwaretesting.com`?**  
   **A:** Unlike SauceDemo or DemoBlaze, it supports all 5 workflows including persistent Order History (`/account/invoices`), uses stable `data-test` attributes, and avoids the SMS OTP, CAPTCHA, and fake-order problems of live Bangladeshi stores.
3. **Q: How did you include Bangladeshi context?**  
   **A:** By registering and checking out with realistic Bangladeshi profile details (`Dhaka`, `Dhanmondi Road 27`, postal code `1205`, country `BD`, `+880` phone format) in the QA sandbox.
4. **Q: What were your final results?**  
   **A:** All 3 browsers passed 4/4 tests (**12/12 total PASS**): Chrome (`40.78s`), Firefox (`43.62s`), and Edge (`47.39s`).
5. **Q: What bugs or problems did you find?**  
   **A:** We caught three app async/UX issues (Step 3 `house_number` wiped by async profile load and not persisted from registration, Step 4 double-`Confirm` layout shift, and Invoice Details flashing `"This invoice doesn't exist."`), plus Edge's `StaleElementReferenceException` on cart deletion and Firefox needing a full `/Applications/Firefox.app` install.
