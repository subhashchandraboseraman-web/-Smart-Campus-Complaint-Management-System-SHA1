
import sqlite3
from pathlib import Path
from datetime import datetime


# ==========================================
# 1. DATABASE CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent

DATABASE_DIR = BASE_DIR / "database"

DATABASE_DIR.mkdir(parents=True, exist_ok=True)

DATABASE_PATH = DATABASE_DIR / "smart_campus.db"


# ==========================================
# 2. DATABASE CONNECTION
# ==========================================

def get_connection():
    """
    Create and return a SQLite database connection.
    """

    connection = sqlite3.connect(DATABASE_PATH)

    # Enable foreign-key constraints
    connection.execute("PRAGMA foreign_keys = ON")

    # Return database rows as dictionary-like objects
    connection.row_factory = sqlite3.Row

    return connection


# ==========================================
# 3. INITIALIZE DATABASE
# ==========================================



def initialize_database():
    """
    Initialize complaints and users tables.
    Preserve all existing complaint records.
    """

    connection = get_connection()
    cursor = connection.cursor()

    # Create complaints table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS complaints (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_name TEXT NOT NULL,
            department TEXT NOT NULL,
            title TEXT NOT NULL,
            description TEXT NOT NULL,
            category TEXT NOT NULL,
            priority TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'Submitted',
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL,
            confidence REAL DEFAULT 0,
            review_required INTEGER DEFAULT 0,
            is_category_corrected INTEGER DEFAULT 0
        )
    """)

    # Create users table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name TEXT NOT NULL,
            register_number TEXT UNIQUE NOT NULL,
            department TEXT NOT NULL,
            password_hash TEXT NOT NULL,
            password_salt TEXT NOT NULL,
            role TEXT NOT NULL DEFAULT 'student'
                CHECK(role IN ('student', 'staff', 'admin')),
            created_at TEXT NOT NULL,
            is_active INTEGER DEFAULT 1
        )
    """)

    # Create complaint status history table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS complaint_status_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            complaint_id INTEGER NOT NULL,
            old_status TEXT,
            new_status TEXT NOT NULL,
            changed_at TEXT NOT NULL,
            FOREIGN KEY (complaint_id) REFERENCES complaints(id)
        )
    """)

    # Create student notifications table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS notifications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            register_number TEXT NOT NULL,
            complaint_id INTEGER NOT NULL,
            message TEXT NOT NULL,
            is_read INTEGER DEFAULT 0,
            created_at TEXT NOT NULL,
            FOREIGN KEY (complaint_id) REFERENCES complaints(id)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS complaint_feedback (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            complaint_id INTEGER NOT NULL UNIQUE,
            register_number TEXT NOT NULL,
            rating INTEGER NOT NULL CHECK(rating BETWEEN 1 AND 5),
            feedback TEXT,
            created_at TEXT NOT NULL,
            FOREIGN KEY (complaint_id) REFERENCES complaints(id)
        )
    """)

    # Check existing complaint columns
    cursor.execute("PRAGMA table_info(complaints)")

    existing_columns = [
        column["name"] for column in cursor.fetchall()
    ]

    # Safely add missing columns
    if "confidence" not in existing_columns:
        cursor.execute("""
            ALTER TABLE complaints
            ADD COLUMN confidence REAL DEFAULT 0
        """)

    if "review_required" not in existing_columns:
        cursor.execute("""
            ALTER TABLE complaints
            ADD COLUMN review_required INTEGER DEFAULT 0
        """)

    if "is_category_corrected" not in existing_columns:
        cursor.execute("""
            ALTER TABLE complaints
            ADD COLUMN is_category_corrected INTEGER DEFAULT 0
        """)

    # Link complaints to registered student accounts
    if "register_number" not in existing_columns:
        cursor.execute("""
            ALTER TABLE complaints
            ADD COLUMN register_number TEXT
        """)


    # Safely add student profile photo support
    cursor.execute("PRAGMA table_info(users)")

    existing_user_columns = [
        column["name"] for column in cursor.fetchall()
    ]

    if "profile_photo" not in existing_user_columns:
        cursor.execute("""
            ALTER TABLE users
            ADD COLUMN profile_photo TEXT
        """)


    # Create indexes for frequently used database queries
    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_complaints_student_history
        ON complaints(register_number, id DESC)
    """)

    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_status_history_complaint
        ON complaint_status_history(complaint_id, id)
    """)

    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_notifications_student
        ON notifications(register_number, id DESC)
    """)

    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_feedback_student
        ON complaint_feedback(register_number, id DESC)
    """)



    connection.commit()
    connection.close()


# ==========================================
# 4. ADD NEW COMPLAINT
# ==========================================




def add_complaint(
    student_name,
    department,
    title,
    description,
    category,
    priority,
    confidence=0,
    register_number=None
):
    """
    Save a complaint along with its AI confidence score.
    Low-confidence predictions are flagged for admin review.
    """

    connection = get_connection()

    try:
        cursor = connection.cursor()

        current_time = datetime.now().strftime(
            "%Y-%m-%d %H:%M:%S"
        )

        review_required = 1 if confidence < 60 else 0

        cursor.execute("""
            INSERT INTO complaints (
                student_name,
                department,
                title,
                description,
                category,
                priority,
                status,
                created_at,
                updated_at,
                confidence,
                review_required,
                register_number
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            student_name,
            department,
            title,
            description,
            category,
            priority,
            "Submitted",
            current_time,
            current_time,
            confidence,
            review_required,
            register_number
        ))

        complaint_id = cursor.lastrowid
        connection.commit()

        return complaint_id

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()



# ==========================================
# 5. GET ALL COMPLAINTS
# ==========================================

def get_all_complaints():
    """
    Retrieve all complaints from the database.
    """

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute("""
        SELECT *
        FROM complaints
        ORDER BY id DESC
    """)

    complaints = cursor.fetchall()

    connection.close()

    return [
        dict(row) for row in complaints
    ]


# ==========================================
# GET COMPLAINTS BY STUDENT REGISTER NUMBER
# ==========================================

def get_complaints_by_student(register_number):
    """
    Retrieve complaints submitted by a particular student.
    """

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT *
        FROM complaints
        WHERE register_number = ?
        ORDER BY id DESC
    """, (register_number,))

    complaints = cursor.fetchall()

    connection.close()

    return [dict(row) for row in complaints]



# ==========================================
# 6. GET COMPLAINT BY ID
# ==========================================

def get_complaint_by_id(complaint_id):
    """
    Retrieve a particular complaint using its ID.
    """

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute("""
        SELECT *
        FROM complaints
        WHERE id = ?
    """, (complaint_id,))

    complaint = cursor.fetchone()

    connection.close()

    if complaint:
        return dict(complaint)

    return None



# ==========================================
# 7. UPDATE COMPLAINT STATUS
# ==========================================


def update_complaint_status(complaint_id, new_status):
    """
    Update complaint status and record status history.
    """

    allowed_statuses = [
        "Submitted",
        "In Progress",
        "Resolved"
    ]

    if new_status not in allowed_statuses:
        raise ValueError("Invalid complaint status")

    connection = get_connection()
    cursor = connection.cursor()

    try:
        # Get current complaint status
        cursor.execute("""
            SELECT status
            FROM complaints
            WHERE id = ?
        """, (complaint_id,))

        complaint = cursor.fetchone()

        if complaint is None:
            return False

        old_status = complaint["status"]

        # Record only actual status changes
        if old_status != new_status:

            updated_time = datetime.now().strftime(
                "%Y-%m-%d %H:%M:%S"
            )

            cursor.execute("""
                UPDATE complaints
                SET status = ?, updated_at = ?
                WHERE id = ?
            """, (
                new_status,
                updated_time,
                complaint_id
            ))

            cursor.execute("""
                INSERT INTO complaint_status_history (
                    complaint_id,
                    old_status,
                    new_status,
                    changed_at
                )
                VALUES (?, ?, ?, ?)
            """, (
                complaint_id,
                old_status,
                new_status,
                updated_time
            ))

            # Create notification only after an actual change
            cursor.execute("""
                SELECT register_number, title
                FROM complaints
                WHERE id = ?
            """, (complaint_id,))

            student_complaint = cursor.fetchone()

            if student_complaint and student_complaint["register_number"]:
                message = (
                    f"Your complaint '{student_complaint['title']}' "
                    f"status has changed to {new_status}."
                )

                cursor.execute("""
                    INSERT INTO notifications (
                        register_number,
                        complaint_id,
                        message,
                        is_read,
                        created_at
                    )
                    VALUES (?, ?, ?, 0, ?)
                """, (
                    student_complaint["register_number"],
                    complaint_id,
                    message,
                    updated_time
                ))

        connection.commit()

        return True

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()

# ==========================================
# 8. GET COMPLAINT STATISTICS
# ==========================================

def get_complaint_statistics():
    """
    Calculate total, submitted, in-progress
    and resolved complaint counts.
    """

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute("""
        SELECT

            COUNT(*) AS total,

            SUM(
                CASE
                    WHEN status = 'Submitted'
                    THEN 1
                    ELSE 0
                END
            ) AS submitted,

            SUM(
                CASE
                    WHEN status = 'In Progress'
                    THEN 1
                    ELSE 0
                END
            ) AS in_progress,

            SUM(
                CASE
                    WHEN status = 'Resolved'
                    THEN 1
                    ELSE 0
                END
            ) AS resolved

        FROM complaints
    """)

    result = cursor.fetchone()

    connection.close()

    return {

        "total": result["total"] or 0,

        "submitted": result["submitted"] or 0,

        "in_progress": result["in_progress"] or 0,

        "resolved": result["resolved"] or 0

    }


# ==========================================
# 9. DELETE COMPLAINT
# ==========================================

def delete_complaint(complaint_id):
    """
    Delete a complaint using its ID.
    """

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute("""
        DELETE FROM complaints
        WHERE id = ?
    """, (complaint_id,))

    deleted = cursor.rowcount > 0

    connection.commit()

    connection.close()

    return deleted


# ==========================================
# 10. GET COMPLAINTS BY CATEGORY
# ==========================================

def get_complaints_by_category():
    """
    Return complaint counts grouped by category.
    """

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            category,
            COUNT(*) AS count

        FROM complaints

        GROUP BY category

        ORDER BY count DESC
    """)

    results = cursor.fetchall()

    connection.close()

    return [
        dict(row) for row in results
    ]


# ==========================================
# 11. GET COMPLAINTS BY PRIORITY
# ==========================================

def get_complaints_by_priority():
    """
    Return complaint counts grouped by priority.
    """

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            priority,
            COUNT(*) AS count

        FROM complaints

        GROUP BY priority

        ORDER BY count DESC
    """)

    results = cursor.fetchall()

    connection.close()

    return [
        dict(row) for row in results
    ]



# ==========================================
# 12. GET COMPLAINTS REQUIRING AI REVIEW
# ==========================================

def get_complaints_requiring_review():
    """
    Retrieve complaints flagged for manual AI review.
    """

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT *
        FROM complaints
        WHERE review_required = 1
        ORDER BY confidence ASC
    """)

    complaints = cursor.fetchall()

    connection.close()

    return [dict(row) for row in complaints]


# ==========================================
# 13. ADMIN MANUAL CATEGORY CORRECTION
# ==========================================

def correct_complaint_category(complaint_id, new_category):
    """
    Allow admin to correct an incorrectly predicted category.
    """

    allowed_categories = [
        "Wi-Fi",
        "Electrical",
        "Laboratory",
        "Water",
        "Cleanliness"
    ]

    if new_category not in allowed_categories:
        raise ValueError("Invalid complaint category")

    connection = get_connection()
    cursor = connection.cursor()

    updated_time = datetime.now().strftime(
        "%Y-%m-%d %H:%M:%S"
    )

    cursor.execute("""
        UPDATE complaints
        SET
            category = ?,
            review_required = 0,
            is_category_corrected = 1,
            updated_at = ?
        WHERE id = ?
    """, (
        new_category,
        updated_time,
        complaint_id
    ))

    updated = cursor.rowcount > 0

    connection.commit()
    connection.close()

    return updated



import hashlib
import secrets
import hmac
import sqlite3
from datetime import datetime


def hash_password(password, salt=None):
    if salt is None:
        salt = secrets.token_hex(16)

    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt.encode("utf-8"),
        600000
    ).hex()

    return password_hash, salt


def register_student(full_name, register_number, department, password):
    password_hash, salt = hash_password(password)

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO users (
                full_name,
                register_number,
                department,
                password_hash,
                password_salt,
                role,
                created_at,
                is_active
            )
            VALUES (?, ?, ?, ?, ?, 'student', ?, 1)
        """, (
            full_name,
            register_number,
            department,
            password_hash,
            salt,
            datetime.now().isoformat()
        ))

        connection.commit()
        return True

    except sqlite3.IntegrityError:
        return False

    finally:
        connection.close()


def authenticate_user(register_number, password):
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT * FROM users
            WHERE register_number = ? AND is_active = 1
        """, (register_number,))

        user = cursor.fetchone()

        if user is None:
            return None

        user = dict(user)

        calculated_hash, _ = hash_password(
            password,
            user["password_salt"]
        )

        if not hmac.compare_digest(
            calculated_hash,
            user["password_hash"]
        ):
            return None

        user.pop("password_hash", None)
        user.pop("password_salt", None)

        return user

    finally:
        connection.close()


def update_student_profile_photo(register_number, photo_path):
    """
    Update the profile photo for the specified student account.
    """
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            UPDATE users
            SET profile_photo = ?
            WHERE register_number = ?
              AND role = 'student'
              AND is_active = 1
        """, (photo_path, register_number))

        connection.commit()

        return cursor.rowcount == 1

    finally:
        connection.close()



# ==========================================
# GET COMPLAINT STATUS HISTORY
# ==========================================

def get_complaint_status_history(complaint_id):
    """Retrieve status changes for a complaint."""

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT old_status, new_status, changed_at
        FROM complaint_status_history
        WHERE complaint_id = ?
        ORDER BY id ASC
    """, (complaint_id,))

    history = cursor.fetchall()
    connection.close()

    return [dict(row) for row in history]


# ==========================================
# GET STUDENT NOTIFICATIONS
# ==========================================

def get_student_notifications(register_number):
    """Retrieve notifications for a student."""

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT *
        FROM notifications
        WHERE register_number = ?
        ORDER BY id DESC
    """, (register_number,))

    notifications = cursor.fetchall()
    connection.close()

    return [dict(row) for row in notifications]

# ==========================================
# MARK STUDENT NOTIFICATION AS READ
# ==========================================

def mark_notification_as_read(notification_id, register_number):
    """Mark a student's notification as read."""

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        UPDATE notifications
        SET is_read = 1
        WHERE id = ?
        AND register_number = ?
    """, (notification_id, register_number))

    connection.commit()
    updated = cursor.rowcount > 0
    connection.close()

    return updated


# ==========================================
# MARK ALL STUDENT NOTIFICATIONS AS READ
# ==========================================

def mark_all_notifications_as_read(register_number):
    """Mark all unread notifications for one student as read."""

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            UPDATE notifications
            SET is_read = 1
            WHERE register_number = ?
            AND is_read = 0
        """, (register_number,))

        connection.commit()

        return cursor.rowcount

    finally:
        connection.close()


# ==========================================
# GET ALL NOTIFICATIONS (ADMIN)
# ==========================================

def get_all_notifications():
    """Retrieve all student notifications for admin."""

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            notifications.id,
            notifications.register_number,
            users.full_name,
            notifications.complaint_id,
            notifications.message,
            notifications.is_read,
            notifications.created_at
        FROM notifications
        LEFT JOIN users
            ON notifications.register_number = users.register_number
        ORDER BY notifications.id DESC
    """)

    notifications = cursor.fetchall()
    connection.close()

    return [dict(row) for row in notifications]

# ==========================================
# SUBMIT COMPLAINT FEEDBACK
# ==========================================

def submit_complaint_feedback(
    complaint_id,
    register_number,
    rating,
    feedback
):
    """Save student feedback for a resolved complaint."""

    if not isinstance(rating, int) or not 1 <= rating <= 5:
        raise ValueError("Rating must be between 1 and 5.")

    connection = get_connection()
    cursor = connection.cursor()

    try:
        # Verify complaint belongs to student and is resolved
        cursor.execute("""
            SELECT id
            FROM complaints
            WHERE id = ?
            AND register_number = ?
            AND status = 'Resolved'
        """, (complaint_id, register_number))

        complaint = cursor.fetchone()

        if complaint is None:
            return False

        created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        cursor.execute("""
            INSERT INTO complaint_feedback (
                complaint_id,
                register_number,
                rating,
                feedback,
                created_at
            )
            VALUES (?, ?, ?, ?, ?)
        """, (
            complaint_id,
            register_number,
            rating,
            feedback,
            created_at
        ))

        connection.commit()
        return True

    except sqlite3.IntegrityError:
        connection.rollback()
        return False

    finally:
        connection.close()

# ==========================================
# GET STUDENT COMPLAINT FEEDBACK
# ==========================================

def get_student_complaint_feedback(register_number):
    """Retrieve feedback submitted by a student."""

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT *
        FROM complaint_feedback
        WHERE register_number = ?
        ORDER BY id DESC
    """, (register_number,))

    feedback_records = cursor.fetchall()
    connection.close()

    return [dict(row) for row in feedback_records]



def get_all_complaint_feedback():
    """Retrieve all student complaint feedback for admin."""

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            cf.id,
            cf.complaint_id,
            cf.register_number,
            u.full_name,
            c.title,
            cf.rating,
            cf.feedback,
            cf.created_at
        FROM complaint_feedback cf
        LEFT JOIN users u
            ON cf.register_number = u.register_number
        LEFT JOIN complaints c
            ON cf.complaint_id = c.id
        ORDER BY cf.id DESC
    """)

    feedback_records = cursor.fetchall()
    connection.close()

    return [dict(row) for row in feedback_records]


def get_complaints_by_department():
    """Return complaint counts grouped by department."""

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            department,
            COUNT(*) AS count
        FROM complaints
        GROUP BY department
        ORDER BY count DESC
    """)

    results = cursor.fetchall()
    connection.close()

    return [dict(row) for row in results]

def get_complaint_trends():
    """Return daily complaint counts for trend analysis."""

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            DATE(created_at) AS complaint_date,
            COUNT(*) AS count
        FROM complaints
        GROUP BY DATE(created_at)
        ORDER BY complaint_date ASC
    """)

    results = cursor.fetchall()
    connection.close()

    return [dict(row) for row in results]


def get_complaint_resolution_times():
    """
    Calculate resolution time in hours for resolved complaints.
    """
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            c.id AS complaint_id,
            c.title,
            c.department,
            MIN(h.changed_at) AS resolved_at,
            c.created_at
        FROM complaints c
        JOIN complaint_status_history h
            ON c.id = h.complaint_id
        WHERE h.new_status = 'Resolved'
        GROUP BY c.id
        ORDER BY resolved_at DESC
    """)

    results = cursor.fetchall()
    connection.close()

    resolution_data = []

    for row in results:
        try:
            created_at = datetime.strptime(
                row["created_at"][:19],
                "%Y-%m-%d %H:%M:%S"
            )

            resolved_at = datetime.strptime(
                row["resolved_at"][:19],
                "%Y-%m-%d %H:%M:%S"
            )

            hours = (resolved_at - created_at).total_seconds() / 3600

            if hours >= 0:
                resolution_data.append({
                    "complaint_id": row["complaint_id"],
                    "title": row["title"],
                    "department": row["department"],
                    "resolution_hours": round(hours, 2)
                })

        except (ValueError, TypeError):
            continue

    return resolution_data


# ==========================================
# END OF DATABASE MODULE
# ==========================================
