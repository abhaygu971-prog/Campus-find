"""
CampusFind - College Lost & Found Portal
Backend built with Python Flask and SQLite.

Beginner-friendly, cleanly organized, and easy to explain in a viva.
Run with: python app.py
Open in browser: http://127.0.0.1:5000
"""

import os
import re
import secrets
import sqlite3
import uuid
from datetime import date
from functools import wraps

from flask import (
    Flask,
    abort,
    flash,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from werkzeug.security import check_password_hash, generate_password_hash
from werkzeug.utils import secure_filename

# =============================================================================
# APP CONFIGURATION
# =============================================================================

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
DATABASE_PATH = os.path.join(BASE_DIR, "campusfind.db")
UPLOAD_FOLDER = os.path.join(BASE_DIR, "static", "uploads")

# Only safe image formats are accepted for user uploads
ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "gif", "webp"}
MAX_IMAGE_SIZE_MB = 5

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("CAMPUSFIND_SECRET_KEY", "campusfind-college-mini-project-secret-key-2026")
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["MAX_CONTENT_LENGTH"] = MAX_IMAGE_SIZE_MB * 1024 * 1024

# Admin credentials (change via environment variables in real deployments)
ADMIN_USERNAME = os.environ.get("CAMPUSFIND_ADMIN_USER", "admin")
ADMIN_PASSWORD_HASH = generate_password_hash(
    os.environ.get("CAMPUSFIND_ADMIN_PASS", "admin123")
)

# Standard dropdown options used across forms and filters
CATEGORIES = [
    "Electronics",
    "ID Cards & Wallets",
    "Books & Notes",
    "Keys",
    "Bags & Backpacks",
    "Water Bottles",
    "Clothing & Accessories",
    "Other",
]

SUGGESTED_LOCATIONS = [
    "Central Library",
    "Main Canteen",
    "Block A Corridor",
    "Computer Lab 1",
    "Computer Lab 2",
    "Seminar Hall",
    "Auditorium",
    "Sports Complex",
    "Main Gate Parking",
    "Hostel Block B",
]

# Make sure the uploads directory always exists
os.makedirs(UPLOAD_FOLDER, exist_ok=True)


# =============================================================================
# DATABASE HELPERS
# =============================================================================

def get_db_connection():
    """Open a connection to the SQLite database with dict-like row access."""
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Create the items table automatically on first run and seed 6 sample items."""
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_name TEXT NOT NULL,
            item_name TEXT NOT NULL,
            category TEXT NOT NULL,
            description TEXT NOT NULL,
            location TEXT NOT NULL,
            item_date TEXT NOT NULL,
            contact TEXT NOT NULL,
            image TEXT DEFAULT '',
            report_type TEXT NOT NULL CHECK(report_type IN ('lost', 'found')),
            status TEXT NOT NULL DEFAULT 'active' CHECK(status IN ('active', 'recovered')),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """
    )

    # Seed 6 realistic sample reports only when the table is completely empty
    existing_count = cursor.execute("SELECT COUNT(*) FROM items").fetchone()[0]
    if existing_count == 0:
        sample_items = [
            (
                "Aarav Sharma",
                "Casio fx-991EX Scientific Calculator",
                "Electronics",
                "Black and white Casio ClassWiz scientific calculator with a tiny 'AS' sticker on the back cover. Left on the third desk near the window while revising for the Data Structures exam.",
                "Central Library",
                "2026-12-18",
                "aarav.sharma@college.edu | 9876501234",
                "sample_calculator.svg",
                "lost",
                "active",
            ),
            (
                "Priya Nair",
                "Blue Stainless Steel Water Bottle",
                "Water Bottles",
                "750 ml matte royal blue insulated bottle with a black screw cap. Found on the corner table near the juice counter after lunch break. Currently kept safely with the canteen supervisor.",
                "Main Canteen",
                "2026-12-19",
                "priya.nair@college.edu | 9823405678",
                "sample_bottle.svg",
                "found",
                "active",
            ),
            (
                "Rohan Verma",
                "Black Leather Wallet with College ID",
                "ID Cards & Wallets",
                "Slim black bi-fold leather wallet containing a second-year CSE college ID card, metro pass, and a small amount of cash. Dropped near the notice board during morning assembly.",
                "Block A Corridor",
                "2026-12-15",
                "rohan.verma@college.edu | 9765409876",
                "sample_wallet.svg",
                "lost",
                "recovered",
            ),
            (
                "Sneha Kulkarni",
                "Wireless Earbuds in White Charging Case",
                "Electronics",
                "Compact white Bluetooth earbuds charging case found beside PC-14 after the Python Lab session. The case has about 60% charge and a faint scratch near the hinge.",
                "Computer Lab 2",
                "2026-12-19",
                "sneha.kulkarni@college.edu | 9912304567",
                "sample_earbuds.svg",
                "found",
                "active",
            ),
            (
                "Karthik Reddy",
                "Engineering Mathematics Textbook (Vol. 2)",
                "Books & Notes",
                "Spiral-protected paperback copy of Engineering Mathematics Vol. 2 with handwritten sticky notes on probability and Laplace transforms. Forgotten under a chair after the guest lecture.",
                "Seminar Hall",
                "2026-12-17",
                "karthik.reddy@college.edu | 9845607890",
                "sample_textbook.svg",
                "lost",
                "active",
            ),
            (
                "Ananya Patel",
                "Bike Key with Red Fabric Keychain",
                "Keys",
                "Silver two-wheeler ignition key attached to a braided red keychain and a small brass locker key. Found near the shaded row of scooters close to the security desk.",
                "Main Gate Parking",
                "2026-12-14",
                "ananya.patel@college.edu | 9654302109",
                "sample_keys.svg",
                "found",
                "recovered",
            ),
        ]

        cursor.executemany(
            """
            INSERT INTO items (
                student_name, item_name, category, description,
                location, item_date, contact, image, report_type, status
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            sample_items,
        )

    conn.commit()
    conn.close()


def get_stats(conn):
    """Return summary counts used on the Home Page and Admin Dashboard."""
    total_lost = conn.execute(
        "SELECT COUNT(*) FROM items WHERE report_type = 'lost'"
    ).fetchone()[0]
    total_found = conn.execute(
        "SELECT COUNT(*) FROM items WHERE report_type = 'found'"
    ).fetchone()[0]
    total_recovered = conn.execute(
        "SELECT COUNT(*) FROM items WHERE status = 'recovered'"
    ).fetchone()[0]
    active_lost = conn.execute(
        "SELECT COUNT(*) FROM items WHERE report_type = 'lost' AND status = 'active'"
    ).fetchone()[0]
    active_found = conn.execute(
        "SELECT COUNT(*) FROM items WHERE report_type = 'found' AND status = 'active'"
    ).fetchone()[0]
    total_items = total_lost + total_found
    recovery_rate = round((total_recovered / total_items) * 100) if total_items else 0

    return {
        "total_lost": total_lost,
        "total_found": total_found,
        "total_recovered": total_recovered,
        "active_lost": active_lost,
        "active_found": active_found,
        "total_items": total_items,
        "recovery_rate": recovery_rate,
    }


def get_distinct_locations(conn):
    """Fetch all unique locations stored in the database for filter dropdowns."""
    rows = conn.execute(
        "SELECT DISTINCT location FROM items WHERE TRIM(location) != '' ORDER BY location ASC"
    ).fetchall()
    return [row["location"] for row in rows]


# =============================================================================
# FILE UPLOAD, VALIDATION & SECURITY HELPERS
# =============================================================================

def allowed_file(filename):
    """Check whether the uploaded filename has an allowed image extension."""
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def save_uploaded_image(file_storage):
    """
    Validate and save an uploaded image file inside static/uploads/.
    Returns (saved_filename, error_message).
    """
    if not file_storage or file_storage.filename == "":
        return "", None  # Image upload is optional

    if not allowed_file(file_storage.filename):
        return "", "Invalid image format. Please upload a PNG, JPG, JPEG, GIF, or WEBP file."

    original_name = secure_filename(file_storage.filename)
    extension = original_name.rsplit(".", 1)[1].lower()
    # Add a random prefix so two uploads with the same name never overwrite each other
    unique_filename = f"{uuid.uuid4().hex[:12]}.{extension}"
    save_path = os.path.join(app.config["UPLOAD_FOLDER"], unique_filename)
    file_storage.save(save_path)
    return unique_filename, None


def remove_uploaded_image(filename):
    """Safely delete a user-uploaded image file (keeps bundled sample images intact)."""
    if not filename or filename.startswith("sample_"):
        return

    safe_name = os.path.basename(filename)
    file_path = os.path.join(app.config["UPLOAD_FOLDER"], safe_name)
    if os.path.isfile(file_path):
        try:
            os.remove(file_path)
        except OSError:
            pass


def validate_item_form(form_data, reporter_label):
    """
    Validate Lost/Found item submission fields on the server side.
    Returns (cleaned_data, error_list).
    """
    student_name = form_data.get("student_name", "").strip()
    item_name = form_data.get("item_name", "").strip()
    category = form_data.get("category", "").strip()
    description = form_data.get("description", "").strip()
    location = form_data.get("location", "").strip()
    item_date = form_data.get("item_date", "").strip()
    contact = form_data.get("contact", "").strip()

    errors = []

    if len(student_name) < 2:
        errors.append(f"Please enter a valid {reporter_label.lower()} (at least 2 characters).")
    if len(item_name) < 3:
        errors.append("Please enter an item name (at least 3 characters).")
    if category not in CATEGORIES:
        errors.append("Please select a valid category from the list.")
    if len(description) < 10:
        errors.append("Please provide a clear description (at least 10 characters).")
    if len(location) < 2:
        errors.append("Please enter the campus location.")
    if not item_date:
        errors.append("Please choose a valid date.")
    else:
        try:
            parsed_date = date.fromisoformat(item_date)
            if parsed_date > date.today():
                errors.append("The date cannot be in the future.")
        except ValueError:
            errors.append("Please enter the date in YYYY-MM-DD format.")

    if len(contact) < 6 or not re.search(r"[0-9A-Za-z@]", contact):
        errors.append("Please provide valid contact information (phone number or email).")

    cleaned = {
        "student_name": student_name,
        "item_name": item_name,
        "category": category,
        "description": description,
        "location": location,
        "item_date": item_date,
        "contact": contact,
    }
    return cleaned, errors


def get_csrf_token():
    """Generate or return the CSRF token stored in the user's session."""
    if "csrf_token" not in session:
        session["csrf_token"] = secrets.token_hex(16)
    return session["csrf_token"]


def is_valid_csrf():
    """Verify the submitted CSRF token matches the session token."""
    submitted = request.form.get("csrf_token", "")
    stored = session.get("csrf_token", "")
    return bool(submitted and stored and secrets.compare_digest(submitted, stored))


def admin_required(view_function):
    """Decorator to protect admin routes from unauthorized access."""
    @wraps(view_function)
    def wrapped_view(*args, **kwargs):
        if not session.get("is_admin"):
            flash("Please log in as an administrator to access that page.", "error")
            return redirect(url_for("admin_login", next=request.path))
        return view_function(*args, **kwargs)
    return wrapped_view


@app.context_processor
def inject_globals():
    """Expose helpful values to all Jinja2 templates."""
    return {
        "csrf_token": get_csrf_token,
        "is_admin": session.get("is_admin", False),
        "admin_username": session.get("admin_username", ""),
        "current_year": date.today().year,
        "today_date": date.today().isoformat(),
    }


# =============================================================================
# PUBLIC ROUTES
# =============================================================================

@app.route("/")
def index():
    """Home page showing portal overview, live stats, and recently reported items."""
    conn = get_db_connection()
    stats = get_stats(conn)
    recent_items = conn.execute(
        """
        SELECT id, student_name, item_name, category, description,
               location, item_date, image, report_type, status, created_at
        FROM items
        ORDER BY item_date DESC, id DESC
        LIMIT 6
        """
    ).fetchall()
    conn.close()

    return render_template("index.html", stats=stats, recent_items=recent_items)


def handle_item_report(report_type, template_name, reporter_label):
    """Shared handler for both Report Lost and Report Found pages."""
    form_data = {}

    if request.method == "POST":
        cleaned, errors = validate_item_form(request.form, reporter_label)
        form_data = cleaned

        image_filename = ""
        if not errors:
            image_filename, img_error = save_uploaded_image(request.files.get("image"))
            if img_error:
                errors.append(img_error)

        if errors:
            for error in errors:
                flash(error, "error")
            return render_template(
                template_name,
                categories=CATEGORIES,
                suggested_locations=SUGGESTED_LOCATIONS,
                form_data=form_data,
            )

        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO items (
                student_name, item_name, category, description,
                location, item_date, contact, image, report_type, status
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 'active')
            """,
            (
                cleaned["student_name"],
                cleaned["item_name"],
                cleaned["category"],
                cleaned["description"],
                cleaned["location"],
                cleaned["item_date"],
                cleaned["contact"],
                image_filename,
                report_type,
            ),
        )
        new_item_id = cursor.lastrowid
        conn.commit()
        conn.close()

        label = "Lost item" if report_type == "lost" else "Found item"
        flash(f"{label} report submitted successfully!", "success")
        return redirect(url_for("item_detail", item_id=new_item_id))

    return render_template(
        template_name,
        categories=CATEGORIES,
        suggested_locations=SUGGESTED_LOCATIONS,
        form_data=form_data,
    )


@app.route("/report-lost", methods=["GET", "POST"])
def report_lost():
    """Report a lost item."""
    return handle_item_report("lost", "report_lost.html", "Student Name")


@app.route("/report-found", methods=["GET", "POST"])
def report_found():
    """Report a found item."""
    return handle_item_report("found", "report_found.html", "Finder Name")


@app.route("/browse")
def browse():
    """Browse all items with search and multi-filter support."""
    search_query = request.args.get("q", "").strip()
    report_type = request.args.get("type", "").strip().lower()
    category = request.args.get("category", "").strip()
    location = request.args.get("location", "").strip()
    status = request.args.get("status", "").strip().lower()

    # Build a safe parameterized SQL query based on selected filters
    # Note: 'contact' is intentionally omitted here so it never appears on public cards.
    sql = """
        SELECT id, student_name, item_name, category, description,
               location, item_date, image, report_type, status, created_at
        FROM items
        WHERE 1=1
    """
    params = []

    if search_query:
        sql += " AND (LOWER(item_name) LIKE ? OR LOWER(description) LIKE ? OR LOWER(category) LIKE ?)"
        like_term = f"%{search_query.lower()}%"
        params.extend([like_term, like_term, like_term])

    if report_type in ("lost", "found"):
        sql += " AND report_type = ?"
        params.append(report_type)

    if category:
        sql += " AND category = ?"
        params.append(category)

    if location:
        sql += " AND location = ?"
        params.append(location)

    if status in ("active", "recovered"):
        sql += " AND status = ?"
        params.append(status)

    sql += " ORDER BY CASE WHEN status = 'active' THEN 0 ELSE 1 END, item_date DESC, id DESC"

    conn = get_db_connection()
    items = conn.execute(sql, params).fetchall()
    locations = get_distinct_locations(conn)
    total_all = conn.execute("SELECT COUNT(*) FROM items").fetchone()[0]
    conn.close()

    filters = {
        "q": search_query,
        "type": report_type,
        "category": category,
        "location": location,
        "status": status,
    }

    return render_template(
        "browse.html",
        items=items,
        categories=CATEGORIES,
        locations=locations,
        filters=filters,
        total_all=total_all,
    )


@app.route("/item/<int:item_id>")
def item_detail(item_id):
    """Display full details for a single item, including contact information."""
    conn = get_db_connection()
    item = conn.execute("SELECT * FROM items WHERE id = ?", (item_id,)).fetchone()
    if item is None:
        conn.close()
        abort(404)

    # Fetch up to 3 related items in the same category (excluding contact info)
    related_items = conn.execute(
        """
        SELECT id, student_name, item_name, category, description,
               location, item_date, image, report_type, status, created_at
        FROM items
        WHERE id != ? AND category = ?
        ORDER BY item_date DESC, id DESC
        LIMIT 3
        """,
        (item_id, item["category"]),
    ).fetchall()
    conn.close()

    return render_template("item_detail.html", item=item, related_items=related_items)


# =============================================================================
# ADMIN AUTHENTICATION & DASHBOARD ROUTES
# =============================================================================

@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    """Admin login page."""
    if session.get("is_admin"):
        return redirect(url_for("admin_dashboard"))

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        if username == ADMIN_USERNAME and check_password_hash(ADMIN_PASSWORD_HASH, password):
            session["is_admin"] = True
            session["admin_username"] = username
            session["csrf_token"] = secrets.token_hex(16)
            flash("Welcome back! Logged in to the Admin Dashboard.", "success")

            next_url = request.args.get("next", "")
            if next_url and next_url.startswith("/admin"):
                return redirect(next_url)
            return redirect(url_for("admin_dashboard"))

        flash("Invalid username or password. Please try again.", "error")

    return render_template("admin_login.html")


@app.route("/admin/logout")
def admin_logout():
    """Log out the currently signed-in admin."""
    session.pop("is_admin", None)
    session.pop("admin_username", None)
    flash("You have been logged out safely.", "success")
    return redirect(url_for("index"))


@app.route("/admin")
@admin_required
def admin_dashboard():
    """Admin dashboard with statistics, category chart, and report management table."""
    search_query = request.args.get("q", "").strip()
    report_type = request.args.get("type", "").strip().lower()
    status_filter = request.args.get("status", "").strip().lower()

    sql = "SELECT * FROM items WHERE 1=1"
    params = []

    if search_query:
        sql += " AND (LOWER(item_name) LIKE ? OR LOWER(student_name) LIKE ? OR LOWER(location) LIKE ?)"
        like_term = f"%{search_query.lower()}%"
        params.extend([like_term, like_term, like_term])

    if report_type in ("lost", "found"):
        sql += " AND report_type = ?"
        params.append(report_type)

    if status_filter in ("active", "recovered"):
        sql += " AND status = ?"
        params.append(status_filter)

    sql += " ORDER BY id DESC"

    conn = get_db_connection()
    stats = get_stats(conn)
    items = conn.execute(sql, params).fetchall()

    # Category breakdown for the dashboard visual chart
    category_rows = conn.execute(
        """
        SELECT category, COUNT(*) AS count
        FROM items
        GROUP BY category
        ORDER BY count DESC, category ASC
        """
    ).fetchall()
    conn.close()

    max_cat_count = max((row["count"] for row in category_rows), default=1)
    category_breakdown = [
        {
            "category": row["category"],
            "count": row["count"],
            "percent": round((row["count"] / max_cat_count) * 100),
        }
        for row in category_rows
    ]

    return render_template(
        "admin_dashboard.html",
        stats=stats,
        items=items,
        category_breakdown=category_breakdown,
        filters={"q": search_query, "type": report_type, "status": status_filter},
    )


@app.route("/admin/status/<int:item_id>", methods=["POST"])
@admin_required
def admin_update_status(item_id):
    """Mark an item report as recovered or reopen it as active."""
    if not is_valid_csrf():
        flash("Security token mismatch. Please refresh the page and try again.", "error")
        return redirect(url_for("admin_dashboard"))

    new_status = request.form.get("status", "recovered").strip().lower()
    if new_status not in ("active", "recovered"):
        flash("Invalid status value.", "error")
        return redirect(url_for("admin_dashboard"))

    conn = get_db_connection()
    item = conn.execute("SELECT item_name FROM items WHERE id = ?", (item_id,)).fetchone()
    if item is None:
        conn.close()
        flash("Report not found.", "error")
        return redirect(url_for("admin_dashboard"))

    conn.execute("UPDATE items SET status = ? WHERE id = ?", (new_status, item_id))
    conn.commit()
    conn.close()

    if new_status == "recovered":
        flash(f'"{item["item_name"]}" marked as Recovered.', "success")
    else:
        flash(f'"{item["item_name"]}" reopened as Active.', "success")

    return redirect(url_for("admin_dashboard"))


@app.route("/admin/delete/<int:item_id>", methods=["POST"])
@admin_required
def admin_delete_item(item_id):
    """Delete an inappropriate or duplicate report from the database."""
    if not is_valid_csrf():
        flash("Security token mismatch. Please refresh the page and try again.", "error")
        return redirect(url_for("admin_dashboard"))

    conn = get_db_connection()
    item = conn.execute(
        "SELECT item_name, image FROM items WHERE id = ?", (item_id,)
    ).fetchone()
    if item is None:
        conn.close()
        flash("Report not found.", "error")
        return redirect(url_for("admin_dashboard"))

    conn.execute("DELETE FROM items WHERE id = ?", (item_id,))
    conn.commit()
    conn.close()

    remove_uploaded_image(item["image"])
    flash(f'Report "{item["item_name"]}" has been deleted.', "success")
    return redirect(url_for("admin_dashboard"))


# =============================================================================
# ERROR HANDLERS
# =============================================================================

@app.errorhandler(404)
def page_not_found(error):
    """Friendly 404 error page."""
    return (
        render_template(
            "error.html",
            code=404,
            title="Page Not Found",
            message="The item or page you are looking for doesn't exist or may have been removed.",
        ),
        404,
    )


@app.errorhandler(413)
def file_too_large(error):
    """Friendly message when an uploaded image exceeds MAX_IMAGE_SIZE_MB."""
    flash(f"The uploaded image is too large. Maximum allowed size is {MAX_IMAGE_SIZE_MB} MB.", "error")
    return redirect(request.referrer or url_for("index"))


# Ensure database is initialized when app.py is imported or executed directly
init_db()

if __name__ == "__main__":
    print("=" * 60)
    print(" CampusFind - College Lost & Found Portal")
    print(" Running at: http://127.0.0.1:5000")
    print(f" Default Admin Login -> username: {ADMIN_USERNAME}")
    print("=" * 60)
    app.run(host="127.0.0.1", port=5000, debug=True)
