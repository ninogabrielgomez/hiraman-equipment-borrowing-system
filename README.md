# Hiraman – Equipment Borrowing System

Final Project for **C-PEITEL2B – Dynamic Web Applications and Development Tools**.

**Hiraman** is a Django web application for the **University of the Assumption Science Laboratory**.
Lab staff use it to manage **laboratory equipment**, **student borrowers**, and **borrow records**,
with due dates and overdue tracking.

Only authorized lab staff log in (Django's built-in User). Students do not log in; they are records
that staff manage.

---

## Features

- **Login / logout.** Every page requires login. The login page has a show/hide password button.
- **Dashboard** with live numbers: total equipment, available, borrowed, overdue, and total students.
  It also has tables for overdue items (with days overdue) and the 5 most recent borrows, plus each
  category's total and available items with a small bar.
- **CRUD** (create, read, update, delete) for **Students**, **Equipment**, and **Borrow Records**.
- **Four laboratory equipment categories:** Glassware (Containers), Measuring Tools,
  Heating Equipment, and Holding & Support Tools.
- **Due dates and Overdue status.** A record is overdue when it is still borrowed and the due date has passed.
- **Business rules**
  - Only *Available* equipment can be borrowed.
  - The due date cannot be before the date borrowed.
  - Borrowing sets the equipment to *Borrowed*. Returning or deleting an active record sets it back to *Available*.
  - Editing a borrow record can change only the student and the due date.
  - Students or equipment that have borrow records cannot be deleted. An error message is shown instead.
- **Success and error messages** shown as Bootstrap alerts.
- **Live search and filter** on the Equipment and Borrow Records pages. The data is loaded once
  with the Fetch API, then filtered in JavaScript.
- **Mark as Returned** with the Fetch API, without a page reload.
- **JSON API** with GET and POST endpoints and correct HTTP status codes (200, 201, 400, 401, 404, 405).
- **Sample data command:** `python manage.py seed_data`.

---

## Tech Stack

| Part | Technology |
|---|---|
| Backend | Python 3, Django |
| Settings | python-dotenv (`.env` file) |
| Database | SQLite |
| Frontend | Django templates, Bootstrap 5 + Bootstrap Icons (CDN), Plus Jakarta Sans (Google Fonts) |
| JavaScript | Plain JavaScript, Fetch API |
| Testing | Selenium IDE, Postman |

---

## Folder Structure

```
Equipment Borrowing System/
├── manage.py
├── requirements.txt
├── README.md
├── .gitignore
├── .env.example              # copy to .env
│
├── config/                   # project settings and root URLs
├── core/                     # dashboard + seed_data command
│   └── management/commands/seed_data.py
├── students/                 # Student model, form, CRUD views
├── equipment/                # Equipment model, form, CRUD views
├── borrowing/                # BorrowRecord model, forms, CRUD views
│   └── services.py           # create_borrow(), return_borrow()
├── api/                      # JSON API views (no models)
│
├── templates/
│   ├── base.html
│   ├── partials/             # sidebar navbar, messages, status badge, category pill, logo
│   ├── registration/login.html
│   ├── dashboard/
│   ├── students/
│   ├── equipment/
│   └── borrowing/
│
├── static/
│   ├── css/style.css
│   ├── img/ua-logo.png       # University of the Assumption logo
│   └── js/
│       ├── login.js              # Login page: show/hide password
│       ├── equipment_search.js   # Equipment page: search/filter
│       └── borrow_records.js     # Borrow Records page: search/filter + Mark as Returned
│
└── testing/
    ├── TESTING.md            # how to run the tests
    ├── selenium/             # Selenium IDE project (.side)
    ├── postman/              # Postman collection (.json)
    └── screenshots/
```

---

## Setup (Windows PowerShell)

> If `python` is not found, use `py` for the first command.

```powershell
# 1. Get the project
git clone https://github.com/ninogabrielgomez/hiraman-equipment-borrowing-system.git
cd hiraman-equipment-borrowing-system

# 2. Create and activate the virtual environment
py -m venv venv
.\venv\Scripts\Activate.ps1

# 3. Install the packages
pip install -r requirements.txt

# 4. Create your .env file, then put your own SECRET_KEY inside it
copy .env.example .env

# 5. Create the database tables
python manage.py migrate

# 6. Create a staff login
python manage.py createsuperuser

# 7. (Optional) Add sample data
python manage.py seed_data

# 8. Run the server
python manage.py runserver
```

Open **http://127.0.0.1:8000/** and log in.

**Generate a SECRET_KEY** for your `.env`:
```powershell
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

**`.env` keys**

| Key | Example | Meaning |
|---|---|---|
| `SECRET_KEY` | (long random text) | Django's secret key. Never commit it. |
| `DEBUG` | `True` | Shows detailed error pages. Use `False` in production. |

---

## Sample Data (`seed_data`)

```powershell
python manage.py seed_data
```

It adds **6 students**, **16 laboratory equipment items** (4 in each category), and **6 borrow records**:
2 overdue, 2 borrowed (not yet due), and 2 returned. Dates are counted from today, so the
overdue records are always overdue.

| Category | Serial prefix | Items |
|---|---|---|
| Glassware (Containers) | `GL-` | Beaker, Test tube, Flask (Erlenmeyer flask), Watch glass |
| Measuring Tools | `MT-` | Graduated cylinder, Thermometer, Weighing scale (balance), Dropper |
| Heating Equipment | `HE-` | Bunsen burner, Alcohol lamp, Tripod stand, Wire gauze |
| Holding & Support Tools | `HS-` | Test tube holder, Test tube rack, Crucible tongs, Clamp (with iron stand) |

It is **safe to run twice**. Existing students (same student number), equipment (same serial number),
and borrow records (same student + equipment) are skipped.

To replace old demo data, run `python manage.py seed_data --reset`. It **deletes every borrow record
and every equipment item** first, then adds the sample data again. Students are kept.

---

## Page Routes

| URL | Name | Purpose |
|---|---|---|
| `/` | `core:dashboard` | Dashboard |
| `/accounts/login/` | `login` | Login |
| `/accounts/logout/` | `logout` | Logout (POST form) |
| `/students/` | `students:list` | Student list |
| `/students/add/` | `students:create` | Add student |
| `/students/<id>/edit/` | `students:update` | Edit student |
| `/students/<id>/delete/` | `students:delete` | Delete student (confirm page) |
| `/equipment/` | `equipment:list` | Equipment list + live search/filter |
| `/equipment/add/` | `equipment:create` | Add equipment |
| `/equipment/<id>/edit/` | `equipment:update` | Edit equipment |
| `/equipment/<id>/delete/` | `equipment:delete` | Delete equipment (confirm page) |
| `/borrows/` | `borrowing:list` | Borrow records + filter + Return button |
| `/borrows/add/` | `borrowing:create` | New borrow |
| `/borrows/<id>/edit/` | `borrowing:update` | Edit borrow (student + due date only) |
| `/borrows/<id>/delete/` | `borrowing:delete` | Delete borrow record |
| `/admin/` | — | Django admin |

---

## JSON API

All endpoints need a logged-in session and return JSON.

| Method | URL | Name | Success | Errors |
|---|---|---|---|---|
| GET | `/api/equipment/` | `api:equipment_list` | 200 | 401, 405 |
| GET | `/api/borrows/` | `api:borrow_list` | 200 | 401, 405 |
| POST | `/api/borrows/` | `api:borrow_list` | 201 | 400, 401, 405 |
| POST | `/api/borrows/<id>/return/` | `api:borrow_return` | 200 | 400 (already returned), 401, 404, 405 |

**List response**
```json
{
    "count": 1,
    "results": [
        {"id": 1, "name": "Beaker", "serial_number": "GL-001", "category": "Glassware", "status": "Borrowed"}
    ]
}
```

Each borrow record in `/api/borrows/` has: `id, student_name, equipment_name, date_borrowed, due_date,
date_returned, status, display_status, is_overdue`.

**POST `/api/borrows/` body**
```json
{"student_id": 1, "equipment_id": 5, "due_date": "2026-12-31"}
```

**Error responses**
```json
{"error": "Authentication required."}                    // 401
{"error": "Method not allowed."}                         // 405
{"error": "Borrow record not found."}                    // 404
{"error": "This item has already been returned."}        // 400
{"error": "Invalid borrow data.",                        // 400
 "details": {"equipment": ["This equipment is not available. It may already be borrowed."]}}
```

**CSRF:** CSRF protection is on. POST requests must send the `X-CSRFToken` header with the value of the
`csrftoken` cookie. Our JavaScript does this with `getCookie("csrftoken")`. A POST without it gets
**403 Forbidden** from Django.

---

## Testing

See **[testing/TESTING.md](testing/TESTING.md)** for the full step-by-step guide.

- **Selenium IDE** (`testing/selenium/equipment_borrowing_system.side`) has 6 tests:
  login/logout, add equipment, view the equipment list, update equipment, delete equipment, and
  borrowing an already-borrowed item shows an error.
- **Postman** (`testing/postman/equipment_borrowing_system.postman_collection.json`) has 11 requests:
  login with the CSRF token, GET equipment (200), GET borrows (200), POST borrow (201),
  POST invalid borrow (400), wrong method (405), return (200), return again (400), logout,
  and a request without login (401). It also checks the JSON fields.

Both test files log in as `admin` / `Admin@12345` by default. Create that superuser, or change
the login in the test files.

**Selenium IDE in Chrome or Edge:** if a test fails with *"The page keeping the extension port is moved
into back/forward cache"*, start the browser with its back/forward cache turned off. See
[TESTING.md](testing/TESTING.md), section 2.2.

---

## Group Members

| Name | Role |
|---|---|
| _Name_ | _Role_ |
| _Name_ | _Role_ |
| _Name_ | _Role_ |
