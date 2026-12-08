# Testing Guide

This guide explains how to test the Equipment Borrowing System with **Selenium IDE** (browser tests)
and **Postman** (API tests).

| Folder | Contents |
|---|---|
| `selenium/equipment_borrowing_system.side` | Selenium IDE project (6 tests) |
| `postman/equipment_borrowing_system.postman_collection.json` | Postman collection (11 requests) |
| `screenshots/` | Optional copies of screenshots (they go in the project documentation) |

---

## 1. Before testing

Both test files log in with this account:

| Username | Password |
|---|---|
| `admin` | `Admin@12345` |

Either create that superuser, or change the username/password inside the test files (see below).

```powershell
.\venv\Scripts\Activate.ps1
python manage.py createsuperuser      # username: admin, password: Admin@12345
python manage.py seed_data            # the tests use the sample students and equipment
python manage.py runserver            # keep this running while you test
```

The site must be running at **http://127.0.0.1:8000**.

---

## 2. Selenium IDE

### 2.1 Install and open
1. Install the **Selenium IDE** extension for Chrome or Firefox.
2. Click the Selenium IDE icon, then **Open an existing project**.
3. Choose `testing/selenium/equipment_borrowing_system.side`.
4. If your login is not `admin` / `Admin@12345`: open the test **"0 Set login credentials (edit me)"**
   and change the two `store` values.

### 2.2 Run the tests
- **Run all:** choose the suite **"All tests (run in order)"** on the left, then click **Run all tests**.
- **Run one test:** click the test, then **Run current test**. Every test logs in by itself.

Run tests 2 → 5 in order: test 2 creates the item `SEL-001` that tests 3, 4, and 5 use, and test 5 deletes it.

**If a test fails with "The page keeping the extension port is moved into back/forward cache":**
this is a Chrome/Edge browser feature, not a bug in the app. After a page changes (for example after
Login), the browser freezes the old page and Selenium IDE loses its connection. Turn the feature off:

1. Close the browser completely. In PowerShell (save your open tabs first):
   ```powershell
   Stop-Process -Name msedge -Force      # for Chrome: Stop-Process -Name chrome -Force
   ```
2. Start it again with the feature off:
   ```powershell
   & "C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe" --disable-features=BackForwardCache
   # Chrome: & "C:\Program Files\Google\Chrome\Application\chrome.exe" --disable-features=BackForwardCache
   ```
3. Open `edge://version` (or `chrome://version`). The **Command line** row must include
   `--disable-features=BackForwardCache`. If it does not, the browser was still running in the background:
   repeat steps 1 and 2. To stop that, turn off **Startup boost** and **Continue running background
   extensions and apps** in `edge://settings/system`.
4. Run Selenium IDE in that window.

Before running again after a failed run: delete `SEL-001` on the Equipment page if it exists, and run
`python manage.py seed_data --reset` if test 6 stopped partway.

### 2.3 What each test does

| # | Test | Steps | Expected result |
|---|---|---|---|
| 1 | Login and logout | Log in with a wrong password, then the correct one, then click Logout, then open `/equipment/` | Red login error, then dashboard with your username, then login page; `/equipment/` sends you back to login |
| 2 | Add equipment | Equipment → Add Equipment → name "Selenium Test Laptop", serial "SEL-001", category Glassware (Containers) → Save | Green message: *Equipment "Selenium Test Laptop" was added.* |
| 3 | View equipment list | Open Equipment, wait for the JavaScript table, type "SEL-001" in the search box | Exactly 1 row: "Selenium Test Laptop" with the green **Available** badge |
| 4 | Update equipment | Search "SEL-001" → Edit → change the name to "Selenium Test Laptop Updated" → Save | Green message: *... was updated.* |
| 5 | Delete equipment | Search "SEL-001" → Delete → Yes, Delete | Green message: *... was deleted.* and the search shows *No equipment found.* |
| 6 | Borrow an already-borrowed item | **A.** Borrow "Watch glass (GL-004)" for Juan Dela Cruz. **B.** Open New Borrow again: the watch glass is no longer in the dropdown. **C.** Force the watch glass back into the form (like an old, outdated form) and Save. **D.** Clean up: delete the borrow from step A. | **C** shows the error under the field: *This equipment is not available. It may already be borrowed.* |

**About test 6:** our form never lists borrowed equipment, so a normal user cannot pick it.
Step C uses `execute script` to add the borrowed item back into the dropdown. This copies what happens
when someone submits an old form after the item was already borrowed. The server checks again and
refuses. Step D deletes the borrow record so the test can be run again.

---

## 3. Postman

### 3.1 Import
1. Open Postman → **Import** → choose `testing/postman/equipment_borrowing_system.postman_collection.json`.
2. Click the collection → **Variables** tab. Check these values and click **Save**:

| Variable | Value |
|---|---|
| `baseUrl` | `http://127.0.0.1:8000` |
| `username` / `password` | your superuser login |
| `studentId` | the id of any student (open **Students**, click **Edit**: the number in the URL `/students/<id>/edit/`). After `seed_data` on a new database, `1` is Juan Dela Cruz. |

The other variables (`csrftoken`, `equipmentId`, `borrowId`, `dueDate`) are filled in **automatically** by the scripts.

### 3.2 How login and the CSRF token work in Postman
Our API uses Django's login session, and CSRF protection is **on**. Postman has to act like a browser:

1. **0a. Get login page** opens `/accounts/login/`. Django sends a `csrftoken` cookie. The request's
   **Tests** script saves that value in the `csrftoken` variable.
2. **0b. Log in** sends `username`, `password`, and `csrfmiddlewaretoken={{csrftoken}}` as a form.
   Django answers **302** and sets the `sessionid` cookie. Postman keeps that cookie and sends it with every later request.
   Django gives a **new** csrftoken after login, so the script saves it again.
3. Every **POST** request sends the header `X-CSRFToken: {{csrftoken}}`. This is the same header
   our `borrow_records.js` sends with `fetch()`.

Without the `X-CSRFToken` header, Django blocks a POST with **403 Forbidden** before our API code even runs.

### 3.3 Run the requests
Click the collection → **Run** (Collection Runner) → **Run Equipment Borrowing System API**.
The requests must run **in order**, from top to bottom. Each request has **Tests** that check the
status code and the JSON.

| Request | Method + URL | Expected | What it checks |
|---|---|---|---|
| 0a. Get login page | GET `/accounts/login/` | 200 | Gets the CSRF cookie |
| 0b. Log in | POST `/accounts/login/` | 302 → `/` | Logs in (session cookie) |
| 1. GET equipment | GET `/api/equipment/` | **200** | `count` + `results`; **JSON field check**: every item has `id, name, serial_number, category, status` |
| 2. GET borrows | GET `/api/borrows/` | **200** | **JSON field check**: every record has `id, student_name, equipment_name, date_borrowed, due_date, date_returned, status, display_status, is_overdue` |
| 3. POST borrow | POST `/api/borrows/` | **201** | Body `{"student_id", "equipment_id", "due_date"}`; new record is Borrowed |
| 4. POST invalid borrow | POST `/api/borrows/` | **400** | Same equipment again + past date → `error` and `details` for `equipment` and `due_date` |
| 5. Wrong method | GET `/api/borrows/<id>/return/` | **405** | `{"error": "Method not allowed."}` |
| 6. POST return borrow | POST `/api/borrows/<id>/return/` | **200** | Record becomes Returned |
| 7. POST return again | POST `/api/borrows/<id>/return/` | **400** | `{"error": "This item has already been returned."}` |
| 8. Log out | POST `/accounts/logout/` | 302 | Ends the session |
| 9. Request without login | GET `/api/equipment/` | **401** | `{"error": "Authentication required."}` |

Example body for **3. POST borrow** (`dueDate` is set to 7 days from today by a pre-request script):
```json
{
    "student_id": 1,
    "equipment_id": 5,
    "due_date": "2026-12-14"
}
```

Notes:
- The **401** test uses **GET**. A **POST** without login is stopped earlier by CSRF (403).
- Request 1 picks the first **Available** equipment for request 3. If every item is borrowed, return one first.
- To run the collection again, just run it again. Request 6 returns the item, so it is Available again.

---

## 4. Screenshots for the documentation

Put these screenshots in the **project documentation** as testing evidence.
(The `testing/screenshots/` folder can also hold copies, but this is optional.)

| Screenshot | What to capture |
|---|---|
| `01_login.png` | Login page |
| `02_dashboard.png` | Dashboard with stat cards and the overdue table |
| `03_equipment_list.png` | Equipment list with a search typed in |
| `04_borrow_list.png` | Borrow Records with Overdue / Borrowed / Returned badges |
| `05_mark_returned.png` | The green alert after clicking **Return** |
| `06_selenium_results.png` | Selenium IDE with all tests passed (green) |
| `07_postman_runner.png` | Postman Collection Runner with all tests passed |
| `08_postman_401.png` | The 401 response |
| `09_postman_400.png` | The 400 response with `details` |
