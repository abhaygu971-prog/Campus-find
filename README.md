# CampusFind – College Lost & Found Portal

A complete, beginner-friendly **College Lost & Found web application** built as a second-year **CSE (AI & Data Science)** mini-project using **HTML, CSS, JavaScript, Python Flask, and SQLite**.

---

## Key Features

- **Home Page (`/`)** – Hero banner, Report Lost / Report Found buttons, live statistics (lost, found, recovered, recovery rate), how-it-works section, and recently reported items.
- **Report Lost Item (`/report-lost`)** – Form with client-side & server-side validation, campus location suggestions, and drag-and-drop image upload with instant preview.
- **Report Found Item (`/report-found`)** – Dedicated form for finders to post discovered items safely.
- **Browse Items (`/browse`)** – Keyword search + filters by **Lost/Found**, **Category**, **Location**, and **Status**.
- **Item Details (`/item/<id>`)** – Full item photo, complete description, date, location, recovery status, related items, and **contact info with one-click Copy button**.
- **Privacy Protection** – Contact details are **hidden on public item cards** and shown only on individual item detail pages (and inside the protected admin panel).
- **Admin Login & Dashboard (`/admin/login`, `/admin`)** – Session-authenticated panel with:
  - Summary statistics cards
  - Category distribution bar chart (live SQLite aggregation)
  - Filterable management table
  - **Mark as Recovered / Reopen** action
  - **Delete Report** action with custom confirmation modal
- **Automatic Setup** – `campusfind.db` and **6 realistic sample item reports** are created automatically on the first run.

---

## Technology Stack

| Layer      | Technology                         |
|------------|------------------------------------|
| Frontend   | HTML5, CSS3, Vanilla JavaScript    |
| Icons      | Font Awesome 6 (Free CDN)          |
| Typography | Google Fonts (Plus Jakarta Sans)   |
| Backend    | Python Flask                       |
| Database   | SQLite 3                           |
| Security   | Werkzeug password hashing & CSRF token check |

No paid APIs or external database servers required.

---

## Project Structure

```text
campus find/
├── app.py                  # Flask backend, SQLite database setup, routes, auth & uploads
├── requirements.txt        # Python dependencies (Flask, Werkzeug)
├── README.md               # Setup guide, schema & viva notes
├── campusfind.db           # Auto-created SQLite database on first run
├── templates/
│   ├── base.html           # Shared navbar, flash messages, footer
│   ├── index.html          # Home page
│   ├── report_lost.html    # Report Lost Item form
│   ├── report_found.html   # Report Found Item form
│   ├── browse.html         # Search & filter all items
│   ├── item_detail.html    # Full item details & contact info
│   ├── admin_login.html    # Admin login page
│   ├── admin_dashboard.html# Admin dashboard & report management
│   └── error.html          # Friendly 404 error page
└── static/
    ├── css/
    │   └── style.css       # Modern blue, white & purple responsive theme
    ├── js/
    │   └── script.js       # Validation, image preview, counters, modal & UI helpers
    └── uploads/            # Sample item illustrations + user-uploaded photos
```

---

## Database Schema (`items` table)

| Column         | Type      | Description                                  |
|----------------|-----------|----------------------------------------------|
| `id`           | INTEGER   | Primary key (auto-increment)                 |
| `student_name` | TEXT      | Name of the student or finder                |
| `item_name`    | TEXT      | Title of the lost/found item                 |
| `category`     | TEXT      | Electronics, Books & Notes, Keys, etc.       |
| `description`  | TEXT      | Detailed description of the item             |
| `location`     | TEXT      | Last seen or found campus location           |
| `item_date`    | TEXT      | Date lost or found (`YYYY-MM-DD`)            |
| `contact`      | TEXT      | Email/phone (hidden on public cards)         |
| `image`        | TEXT      | Stored filename inside `static/uploads/`     |
| `report_type`  | TEXT      | `'lost'` or `'found'`                        |
| `status`       | TEXT      | `'active'` or `'recovered'`                  |
| `created_at`   | TIMESTAMP | Automatic insertion timestamp                |

---

## How to Run on Windows

Open **PowerShell** or **Command Prompt** inside the project folder and run:

```powershell
# 1. (Optional) Create and activate a virtual environment
python -m venv venv
venv\Scripts\activate

# 2. Install required Python packages
pip install -r requirements.txt

# 3. Start the Flask server
python app.py
```

Then open your browser and visit:

```text
http://127.0.0.1:5000
```

> **Note:** On some Windows systems where `python` is not on PATH, use `py -m venv venv`, `py -m pip install -r requirements.txt`, and `py app.py`.

---

## Default Admin Credentials

- **URL:** `http://127.0.0.1:5000/admin/login`
- **Username:** `admin`
- **Password:** `admin123`

*(You can override these safely using environment variables `CAMPUSFIND_ADMIN_USER`, `CAMPUSFIND_ADMIN_PASS`, and `CAMPUSFIND_SECRET_KEY`.)*

---

## Quick Viva Explanation Points

1. **Why Flask & SQLite?**  
   Flask is a lightweight Python web framework that maps URLs directly to Python functions (`@app.route`), and SQLite is a serverless file-based database (`campusfind.db`) built right into Python's standard library.
2. **How is SQL Injection prevented?**  
   All SQL queries use `?` parameterized placeholders (e.g., `WHERE report_type = ?`) instead of string concatenation.
3. **How are uploaded images handled safely?**  
   Only safe image extensions (`png`, `jpg`, `jpeg`, `gif`, `webp`) under 5 MB are allowed, filenames are sanitized with `secure_filename`, and a random UUID prefix prevents overwriting existing files.
4. **How are Admin routes protected?**  
   A custom `@admin_required` decorator checks `session.get("is_admin")`, passwords are verified via Werkzeug hashing (`check_password_hash`), and POST actions validate a session CSRF token.
5. **How is user privacy maintained?**  
   Queries powering the public Home and Browse pages intentionally exclude the `contact` column; contact information is only queried on `/item/<id>` and the authenticated `/admin` dashboard.
