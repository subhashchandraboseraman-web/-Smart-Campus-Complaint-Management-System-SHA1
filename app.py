
import streamlit as st
import pandas as pd
import re
import hmac
import html
import os
import uuid
from PIL import Image
from datetime import datetime
import plotly.express as px
from io import BytesIO
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from collections import Counter
from io import BytesIO
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.platypus import (
    SimpleDocTemplate,
    Table,
    TableStyle,
    Paragraph,
    Spacer
)
from reportlab.lib.styles import getSampleStyleSheet

from database import (
    initialize_database,
    add_complaint,
    get_complaints_by_category,
    get_all_complaint_feedback,
    mark_all_notifications_as_read,
    get_all_complaints,
    get_complaint_resolution_times,
    get_complaint_statistics,
    get_complaint_status_history,
    get_student_notifications,
    get_complaints_by_department,
    mark_notification_as_read,
    submit_complaint_feedback,
    update_complaint_status,
    get_complaints_by_category,
    get_complaints_by_priority,
    get_complaints_requiring_review,
    correct_complaint_category,
    register_student,
    authenticate_user,
    update_student_profile_photo,
    get_complaints_by_student,
    get_complaint_status_history,
    get_student_notifications,
    mark_notification_as_read,
    get_all_notifications,
    submit_complaint_feedback,
    get_student_complaint_feedback,
    get_complaint_trends
)

from classifier import predict_category

def validate_password(password):
    if len(password) < 8:
        return False, "Password must contain at least 8 characters."

    if not re.search(r"[A-Z]", password):
        return False, "Password must contain at least one uppercase letter."

    if not re.search(r"[a-z]", password):
        return False, "Password must contain at least one lowercase letter."

    if not re.search(r"\d", password):
        return False, "Password must contain at least one number."

    if not re.search(r"[!@#$%^&*(),.?\":{}|<>_\-+=\[\]\\/~`]", password):
        return False, "Password must contain at least one special character."

    return True, "Password is strong."

st.set_page_config(
    page_title="Smart Campus Complaint System",
    page_icon="🎓",
    layout="wide"
)

initialize_database()
# Student authentication session
if "student_authenticated" not in st.session_state:
    st.session_state.student_authenticated = False

if "student_user" not in st.session_state:
    st.session_state.student_user = None


st.markdown("""
<style>

/* ===== PREMIUM NAVY BACKGROUND ===== */
.stApp {
    background: linear-gradient(
        135deg,
        #0b1120 0%,
        #111c35 50%,
        #172554 100%
    );
    color: #f8fafc;
}

/* Main content spacing */
.main .block-container {
    max-width: 1250px;
    padding-top: 2rem;
    padding-bottom: 3rem;
}

/* ===== HEADINGS ===== */
.stApp h1,
.stApp h2,
.stApp h3,
.stApp h4 {
    color: #f8fafc !important;
    font-weight: 750;
}

.main-title {
    font-size: 35px;
    font-weight: 850;
    color: #93c5fd !important;
    letter-spacing: -0.8px;
}

/* ===== GENERAL TEXT ===== */
.stApp p,
.stApp label,
.stApp li,
.stApp [data-testid="stCaptionContainer"] {
    color: #cbd5e1;
}

/* ===== PREMIUM CARDS ===== */
div[data-testid="stVerticalBlockBorderWrapper"] {
    background: linear-gradient(
        145deg,
        #1e293b,
        #172554
    ) !important;
    border: 1px solid #334b73 !important;
    border-radius: 16px !important;
    padding: 12px;
    box-shadow: 0 8px 24px rgba(0, 0, 0, 0.20);
}

/* ===== METRIC CARDS ===== */
div[data-testid="stMetric"] {
    background: linear-gradient(
        145deg,
        #1e3a8a,
        #312e81
    );
    border: 1px solid #4f65a5;
    padding: 18px;
    border-radius: 16px;
    box-shadow: 0 8px 20px rgba(0, 0, 0, 0.20);
}

div[data-testid="stMetricLabel"] {
    color: #bfdbfe !important;
}

div[data-testid="stMetricValue"] {
    color: #ffffff !important;
}


/* ===== PREMIUM METRIC CARD HOVER ===== */
div[data-testid="stMetric"] {
    min-height: 115px;
    transition: transform 0.25s ease,
                box-shadow 0.25s ease,
                border-color 0.25s ease;
    border: 1px solid #5269b5;
}

div[data-testid="stMetric"]:hover {
    transform: translateY(-4px);
    box-shadow: 0 12px 28px rgba(59, 130, 246, 0.25);
    border-color: #93c5fd;
}

div[data-testid="stMetricLabel"] {
    font-size: 0.95rem;
    font-weight: 600;
}

div[data-testid="stMetricValue"] {
    font-size: 2rem;
    font-weight: 800;
    letter-spacing: -0.5px;
}


/* ===== BUTTONS ===== */
div.stButton > button {
    background: linear-gradient(
        135deg,
        #2563eb,
        #7c3aed
    ) !important;
    color: #ffffff !important;
    border: 1px solid #60a5fa !important;
    border-radius: 11px !important;
    min-height: 44px;
    font-weight: 700;
    transition: all 0.25s ease;
}

div.stButton > button:hover {
    background: linear-gradient(
        135deg,
        #1d4ed8,
        #6d28d9
    ) !important;
    transform: translateY(-2px);
    box-shadow: 0 7px 20px rgba(59, 130, 246, 0.3);
}

/* ===== FORM SUBMIT BUTTONS ===== */
div[data-testid="stFormSubmitButton"] > button {
    background: linear-gradient(
        135deg,
        #2563eb,
        #7c3aed
    ) !important;
    color: #ffffff !important;
    border: 1px solid #60a5fa !important;
    border-radius: 12px !important;
    min-height: 48px !important;
    font-size: 16px !important;
    font-weight: 800 !important;
    transition: all 0.25s ease !important;
}

div[data-testid="stFormSubmitButton"] > button:hover {
    background: linear-gradient(
        135deg,
        #1d4ed8,
        #6d28d9
    ) !important;
    transform: translateY(-2px);
    box-shadow: 0 7px 20px rgba(59, 130, 246, 0.3);
}

/* ===== EXPANDERS ===== */
div[data-testid="stExpander"] {
    background: #172554 !important;
    border: 1px solid #3b528b !important;
    border-radius: 14px !important;
}

div[data-testid="stExpander"] summary {
    color: #ffffff !important;
}

/* ===== INPUT FIELDS ===== */
.stTextInput input,
.stTextArea textarea,
.stSelectbox div[data-baseweb="select"] {
    background-color: #1e293b !important;
    color: #ffffff !important;
    border-color: #475569 !important;
}

/* ===== DATAFRAMES ===== */
div[data-testid="stDataFrame"] {
    border: 1px solid #334b73;
    border-radius: 12px;
}

/* ===== DIVIDERS ===== */
.stApp hr {
    border-color: #334155;
    margin-top: 0.5rem !important;
    margin-bottom: 0.5rem !important;
}

/* ===== IMAGES ===== */
div[data-testid="stImage"] img {
    border-radius: 16px;
    border: 2px solid #60a5fa;
}


/* ===== PREMIUM SIDEBAR ===== */
section[data-testid="stSidebar"] {
    background: linear-gradient(
        180deg,
        #111827 0%,
        #172554 100%
    ) !important;
    border-right: 1px solid #334b73;
}

section[data-testid="stSidebar"] h1 {
    color: #93c5fd !important;
    font-weight: 800;
    letter-spacing: -0.5px;
}

section[data-testid="stSidebar"] p {
    color: #94a3b8 !important;
}

/* Sidebar navigation */
section[data-testid="stSidebar"] div[role="radiogroup"] {
    gap: 8px;
}

section[data-testid="stSidebar"] div[role="radiogroup"] label {
    background: rgba(30, 41, 59, 0.65);
    border: 1px solid transparent;
    border-radius: 10px;
    padding: 10px 12px;
    transition: all 0.2s ease;
}

section[data-testid="stSidebar"] div[role="radiogroup"] label:hover {
    background: #263b63;
    border-color: #60a5fa;
}

section[data-testid="stSidebar"] div[role="radiogroup"] label:has(input:checked) {
    background: linear-gradient(
        135deg,
        #1d4ed8,
        #6d28d9
    );
    border: 1px solid #60a5fa;
}

/* Sidebar separators */
section[data-testid="stSidebar"] hr {
    border-color: #334155;
}


/* ===== PREMIUM FORM CONTROLS ===== */

.stTextInput input,
.stTextArea textarea,
.stNumberInput input {
    border: 1px solid #475569 !important;
    border-radius: 10px !important;
    padding: 10px 12px !important;
    transition: all 0.2s ease;
}

/* Focus effect */
.stTextInput input:focus,
.stTextArea textarea:focus,
.stNumberInput input:focus {
    border: 1px solid #60a5fa !important;
    box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.18) !important;
}

/* Hover effect */
.stTextInput input:hover,
.stTextArea textarea:hover,
.stNumberInput input:hover {
    border-color: #818cf8 !important;
    background-color: #24334d !important;
}

/* Select boxes */
div[data-testid="stSelectbox"] div[data-baseweb="select"] {
    border-radius: 10px !important;
}

div[data-testid="stSelectbox"] div[data-baseweb="select"] > div {
    background: #1e293b !important;
    border: 1px solid #475569 !important;
    color: #f8fafc !important;
}

/* Form containers */
div[data-testid="stForm"] {
    background: rgba(30, 41, 59, 0.55);
    border: 1px solid #334b73;
    border-radius: 16px;
    padding: 22px;
    box-shadow: 0 8px 24px rgba(0, 0, 0, 0.18);
}

/* Input labels */
.stTextInput label,
.stTextArea label,
.stSelectbox label,
.stNumberInput label {
    color: #bfdbfe !important;
    font-weight: 600 !important;
}


/* ===== RESPONSIVE ===== */
@media (max-width: 768px) {
    .main .block-container {
        padding-left: 1rem;
        padding-right: 1rem;
    }

    .main-title {
        font-size: 27px;
    }
}

</style>
""", unsafe_allow_html=True)




st.sidebar.title("🎓 Smart Campus")
st.sidebar.caption("Complaint Management System")

def generate_complaint_excel(complaints):
    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "Complaint Report"

    headers = [
        "Complaint ID",
        "Student Name",
        "Department",
        "Title",
        "Description",
        "Category",
        "Priority",
        "Status",
        "Created At"
    ]

    sheet.append(headers)

    # Style the header row
    for cell in sheet[1]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill(
            start_color="1F4E78",
            end_color="1F4E78",
            fill_type="solid"
        )
        cell.alignment = Alignment(horizontal="center")

    # Add complaint records
    for complaint in complaints:
        sheet.append([
            complaint.get("id", ""),
            complaint.get("student_name", ""),
            complaint.get("department", ""),
            complaint.get("title", ""),
            complaint.get("description", ""),
            complaint.get("category", ""),
            complaint.get("priority", ""),
            complaint.get("status", ""),
            complaint.get("created_at", "")
        ])

    # Adjust column widths
    for column in sheet.columns:
        max_length = max(
            len(str(cell.value or "")) for cell in column
        )
        sheet.column_dimensions[column[0].column_letter].width = min(
            max_length + 3, 40
        )

    buffer = BytesIO()
    workbook.save(buffer)
    buffer.seek(0)

    return buffer.getvalue()


def generate_complaint_pdf(complaints):
    buffer = BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=landscape(A4),
        rightMargin=25,
        leftMargin=25,
        topMargin=25,
        bottomMargin=25
    )

    styles = getSampleStyleSheet()
    elements = []

    elements.append(
        Paragraph("Smart Campus Complaint Report", styles["Title"])
    )
    elements.append(Spacer(1, 15))

    headers = [
        "ID", "Student", "Department", "Title",
        "Category", "Priority", "Status", "Created At"
    ]

    table_data = [headers]

    for complaint in complaints:
        table_data.append([
            str(complaint.get("id", "")),
            str(complaint.get("student_name", "")),
            str(complaint.get("department", "")),
            Paragraph(str(complaint.get("title", "")), styles["BodyText"]),
            str(complaint.get("category", "")),
            str(complaint.get("priority", "")),
            str(complaint.get("status", "")),
            str(complaint.get("created_at", ""))
        ])

    report_table = Table(
        table_data,
        repeatRows=1,
        colWidths=[35, 75, 65, 150, 75, 55, 65, 100]
    )

    report_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1F4E78")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1),
         [colors.white, colors.whitesmoke]),
        ("PADDING", (0, 0), (-1, -1), 5)
    ]))

    elements.append(report_table)
    document.build(elements)

    return buffer.getvalue()


# Navigation
page = st.sidebar.radio(
    "Navigation",
    ["Student Portal", "Submit Complaint", "Admin Dashboard", "About Project"]
)


# ==========================================
# STUDENT PROFILE PHOTO MANAGEMENT
# ==========================================

def save_student_profile_photo(uploaded_file):
    """Validate and securely save a student's profile photo."""

    if uploaded_file is None:
        raise ValueError("Please select a photo.")

    photo_data = uploaded_file.getvalue()

    # Maximum upload size: 2 MB
    if len(photo_data) > 2 * 1024 * 1024:
        raise ValueError("Photo size must not exceed 2 MB.")

    try:
        # Verify the uploaded image
        with Image.open(BytesIO(photo_data)) as image:
            if image.format not in ("JPEG", "PNG"):
                raise ValueError("Only JPG, JPEG and PNG images are allowed.")

            if image.width > 5000 or image.height > 5000:
                raise ValueError("Image dimensions must not exceed 5000 x 5000.")

            image.verify()

        # Reopen and convert to a clean JPEG image
        with Image.open(BytesIO(photo_data)) as image:
            clean_image = image.convert("RGB")

            os.makedirs(
                os.path.join("uploads", "student_profiles"),
                exist_ok=True
            )

            filename = f"{uuid.uuid4().hex}.jpg"

            relative_path = os.path.join(
                "uploads",
                "student_profiles",
                filename
            )

            clean_image.save(
                relative_path,
                format="JPEG",
                quality=90,
                optimize=True
            )

        return relative_path

    except (Image.UnidentifiedImageError, OSError):
        raise ValueError("Invalid or corrupted image file.")


# ==========================================
# ADMIN LOGIN & AUTHENTICATION
# ==========================================

if "admin_authenticated" not in st.session_state:
    st.session_state.admin_authenticated = False

# Admin logout

if page == "Admin Dashboard" and st.session_state.admin_authenticated:
    if st.sidebar.button("🚪 Admin Logout", key="admin_logout_button"):
        st.session_state.admin_authenticated = False
        st.rerun()


# Protect the Admin Dashboard
if page == "Admin Dashboard" and not st.session_state.admin_authenticated:

    st.title("🔐 Admin Login")
    st.write("Please log in to access the Admin Dashboard.")

    with st.form("admin_login_form"):
        username = st.text_input("Admin Username")
        password = st.text_input("Admin Password", type="password")

        login_clicked = st.form_submit_button(
            "Login",
            use_container_width=True
        )

    if login_clicked:
        if (
    hmac.compare_digest(
        username.encode("utf-8"),
        st.secrets["admin"]["username"].encode("utf-8")
    )
    and hmac.compare_digest(
        password.encode("utf-8"),
        st.secrets["admin"]["password"].encode("utf-8")
    )
):
            st.session_state.student_authenticated = False
            st.session_state.student_user = None
            st.session_state.admin_authenticated = True
            st.success("Admin login successful!")
            st.rerun()
        else:
            st.error("Invalid username or password.")

    st.stop()



# ==========================================
# STUDENT PORTAL - LOGIN & REGISTRATION
# ==========================================

if page == "Student Portal":

    st.title("🎓 Student Portal")
    st.write("Access your campus complaint account securely.")

    # Show logged-in student details
    if st.session_state.student_authenticated:


        student = st.session_state.student_user


        st.markdown("""
        <div style="
            background: linear-gradient(135deg, #1e3a8a, #312e81, #172554);
            border: 1px solid #4f65a5;
            border-radius: 20px;
            padding: 28px;
            margin: 15px 0 25px 0;
            box-shadow: 0 12px 30px rgba(0,0,0,0.25);
        ">
            <div style="
                color: #93c5fd;
                font-size: 14px;
                font-weight: 700;
                letter-spacing: 2px;
                margin-bottom: 8px;
            ">
                STUDENT PROFILE
            </div>
            <div style="
                color: white;
                font-size: 25px;
                font-weight: 800;
                margin-bottom: 8px;
            ">
                Welcome to Your Campus Portal
            </div>
            <div style="color: #cbd5e1; font-size: 14px;">
                Manage your profile, complaints and notifications in one place.
            </div>
        </div>
        """, unsafe_allow_html=True)

        profile_col1, profile_col2 = st.columns([1, 2])

        with profile_col1:
            photo_path = student.get("profile_photo")

            if photo_path and os.path.isfile(photo_path):
                st.image(photo_path, width=180)
            else:
                st.markdown("""
                <div style="
                    width: 150px;
                    height: 150px;
                    border-radius: 50%;
                    background: linear-gradient(135deg, #2563eb, #7c3aed);
                    display: flex;
                    align-items: center;
                    justify-content: center;
                    font-size: 65px;
                    color: white;
                    border: 4px solid #93c5fd;
                ">👤</div>
                """, unsafe_allow_html=True)

        with profile_col2:
            st.markdown(
                f"<h2 style='color:#93c5fd !important;'>{student['full_name']}</h2>",
                unsafe_allow_html=True
            )

            st.markdown(
                f"<p style='color:#e2e8f0;'>🎓 Register Number: "
                f"<b>{student['register_number']}</b></p>",
                unsafe_allow_html=True
            )

            st.markdown(
                f"<p style='color:#e2e8f0;'>🏫 Department: "
                f"<b>{student['department']}</b></p>",
                unsafe_allow_html=True
            )

            st.markdown(
                "<span style='background:#064e3b;color:#a7f3d0;"
                "padding:6px 14px;border-radius:20px;font-size:12px;'>"
                "● ACTIVE STUDENT ACCOUNT</span>",
                unsafe_allow_html=True
            )


        with st.expander("📸 Update Profile Photo"):
            uploaded_photo = st.file_uploader(
                "Choose your profile photo",
                type=["jpg", "jpeg", "png"],
                key="student_profile_photo",
                help="Maximum size: 2 MB"
            )

            if uploaded_photo is not None:
                try:
                    preview_image = Image.open(
                        BytesIO(uploaded_photo.getvalue())
                    )
                    st.image(
                        preview_image,
                        caption="Photo preview",
                        width=180
                    )
                except Exception:
                    st.error("Unable to preview this image.")

            if st.button("Save Profile Photo", key="save_student_photo"):
                if uploaded_photo is None:
                    st.warning("Please select a photo first.")
                else:
                    try:
                        new_photo_path = save_student_profile_photo(
                            uploaded_photo
                        )

                        updated = update_student_profile_photo(
                            student["register_number"],
                            new_photo_path
                        )

                        if updated:
                            st.session_state.student_user["profile_photo"] = (
                                new_photo_path
                            )
                            st.success("Profile photo updated successfully!")
                            st.rerun()
                        else:
                            st.error("Unable to update your profile photo.")

                    except ValueError as error:
                        st.error(str(error))

        # ==========================================
        # STUDENT NOTIFICATIONS
        # ==========================================

        # ==========================================
        # STUDENT NOTIFICATIONS
        # ==========================================

        student_notifications = get_student_notifications(
            student["register_number"]
        )

        unread_count = sum(
            1 for notification in student_notifications
            if not notification["is_read"]
        )


        st.divider()

        st.markdown("""
        <div style="
            background: linear-gradient(135deg, #1e3a8a, #312e81);
            padding: 18px 22px;
            border-radius: 15px;
            border: 1px solid #4f65a5;
            margin-bottom: 15px;
        ">
            <div style="font-size:23px;font-weight:800;color:white;">
                🔔 Notification Center
            </div>
            <div style="font-size:14px;color:#bfdbfe;">
                Stay updated on your campus complaints.
            </div>
        </div>
        """, unsafe_allow_html=True)

        st.caption(
            f"You have {unread_count} unread notifications."
        )

        if unread_count > 0:
            if st.button(
                "✅ Mark All as Read",
                key="mark_all_notifications_read"
            ):
                updated_count = mark_all_notifications_as_read(
                    student["register_number"]
                )
                st.success(
                    f"{updated_count} notifications marked as read."
                )
                st.rerun()

        if student_notifications:
            for notification in student_notifications:

                is_unread = not notification["is_read"]

                with st.container(border=True):
                    notification_col1, notification_col2 = st.columns(
                        [4, 1]
                    )

                    with notification_col1:
                        if is_unread:
                            st.markdown("### 🔵 New Notification")
                        else:
                            st.markdown("### ✅ Read Notification")

                        st.write(notification["message"])
                        st.caption(
                            f"🕒 {notification['created_at']}"
                        )

                    with notification_col2:
                        if is_unread:
                            st.warning("Unread")

                            if st.button(
                                "Mark as Read",
                                key=f"read_notification_{notification['id']}"
                            ):
                                success = mark_notification_as_read(
                                    notification["id"],
                                    student["register_number"]
                                )

                                if success:
                                    st.success(
                                        "Notification marked as read."
                                    )
                                    st.rerun()
                        else:
                            st.success("Read")
        else:
            st.info(
                "🔔 You're all caught up! No notifications available."
            )



        st.divider()

        st.markdown("""
        <div style="
            background: linear-gradient(135deg, #1e3a8a, #312e81, #172554);
            padding: 20px 24px;
            border-radius: 16px;
            border: 1px solid #4f65a5;
            margin: 15px 0 20px 0;
            box-shadow: 0 8px 24px rgba(0,0,0,0.20);
        ">
            <div style="font-size:23px;font-weight:800;color:white;">
                📊 My Campus Overview
            </div>
            <div style="font-size:14px;color:#bfdbfe;margin-top:5px;">
                Track your complaints and campus activity at a glance.
            </div>
        </div>
        """, unsafe_allow_html=True)

        student_complaints = get_complaints_by_student(
            student["register_number"]
        )

        student_feedback = get_student_complaint_feedback(
            student["register_number"]
        )

        total_complaints = len(student_complaints)

        resolved_complaints = sum(
            1 for complaint in student_complaints
            if complaint["status"] == "Resolved"
        )

        pending_complaints = sum(
            1 for complaint in student_complaints
            if complaint["status"] not in ("Resolved", "Rejected")
        )

        rejected_complaints = sum(
            1 for complaint in student_complaints
            if complaint["status"] == "Rejected"
        )

        metric1, metric2, metric3, metric4 = st.columns(4)

        with metric1:
            with st.container(border=True):
                st.metric(
                    "📌 Total Complaints",
                    total_complaints,
                    help="Total complaints submitted by you."
                )
                st.caption("All submitted complaints")

        with metric2:
            with st.container(border=True):
                st.metric(
                    "⏳ Pending",
                    pending_complaints,
                    help="Complaints not yet resolved or rejected."
                )
                st.caption("Awaiting resolution")

        with metric3:
            with st.container(border=True):
                st.metric(
                    "✅ Resolved",
                    resolved_complaints,
                    help="Complaints successfully resolved."
                )
                st.caption("Successfully completed")

        with metric4:
            with st.container(border=True):
                st.metric(
                    "🔔 Unread Alerts",
                    unread_count,
                    help="Notifications you have not read yet."
                )
                st.caption("New notifications")


        # ==========================================
        # PREMIUM STUDENT COMPLAINT ANALYTICS
        # ==========================================

        if student_complaints:

            status_counts = pd.Series(
                [
                    complaint["status"]
                    for complaint in student_complaints
                ]
            ).value_counts().reset_index()

            status_counts.columns = ["Status", "Count"]

            chart_col1, chart_col2 = st.columns([1.2, 1])

            with chart_col1:

                st.markdown("""
                <div style="
                    background:linear-gradient(135deg,#1e3a8a,#312e81);
                    padding:16px 20px;
                    border-radius:14px;
                    border:1px solid #4f65a5;
                    margin-bottom:12px;
                ">
                    <div style="font-size:19px;font-weight:800;color:white;">
                        📈 Complaint Status Distribution
                    </div>
                    <div style="font-size:13px;color:#bfdbfe;">
                        Visual breakdown of your complaint progress.
                    </div>
                </div>
                """, unsafe_allow_html=True)

                fig = px.pie(
                    status_counts,
                    names="Status",
                    values="Count",
                    hole=0.58,
                    color="Status",
                    color_discrete_map={
                        "Submitted": "#3b82f6",
                        "In Progress": "#f59e0b",
                        "Resolved": "#22c55e",
                        "Rejected": "#ef4444",
                        "Under Review": "#a78bfa"
                    }
                )

                fig.update_traces(
                    textposition="inside",
                    textinfo="percent+value",
                    hole=0.58,
                    marker=dict(
                        line=dict(
                            color="#172554",
                            width=3
                        )
                    )
                )

                fig.update_layout(
                    height=370,
                    margin=dict(t=25, b=25, l=20, r=20),
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(0,0,0,0)",
                    font=dict(
                        color="#e2e8f0",
                        size=13
                    ),
                    legend=dict(
                        orientation="h",
                        yanchor="bottom",
                        y=-0.15,
                        xanchor="center",
                        x=0.5
                    ),
                    showlegend=True
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

            with chart_col2:

                st.markdown("""
                <div style="
                    background:linear-gradient(135deg,#1e3a8a,#312e81);
                    padding:16px 20px;
                    border-radius:14px;
                    border:1px solid #4f65a5;
                    margin-bottom:12px;
                ">
                    <div style="font-size:19px;font-weight:800;color:white;">
                        📊 Complaint Summary
                    </div>
                    <div style="font-size:13px;color:#bfdbfe;">
                        Current status of your submitted complaints.
                    </div>
                </div>
                """, unsafe_allow_html=True)

                st.dataframe(
                    status_counts,
                    hide_index=True,
                    use_container_width=True,
                    height=370,
                    column_config={
                        "Status": st.column_config.TextColumn(
                            "Complaint Status"
                        ),
                        "Count": st.column_config.NumberColumn(
                            "Total",
                            format="%d"
                        )
                    }
                )



        st.divider()

        st.subheader("📋 My Complaints")

        st.caption(
            "Track your submitted complaints, check their latest status, "
            "and review the details of each request."
        )

        if student_complaints:
            for complaint in student_complaints:
                with st.expander(
                    f"📋 Complaint #{complaint['id']} - {complaint['title']}",
                    expanded=False,
                ):
                    col1, col2 = st.columns(2)

                    with col1:
                        st.write("**Category:**", complaint["category"])

                        priority_styles = {
                            "Critical": {
                                "color": "#f87171",
                                "background": "rgba(239,68,68,0.15)",
                                "border": "#ef4444"
                            },
                            "High": {
                                "color": "#fbbf24",
                                "background": "rgba(245,158,11,0.15)",
                                "border": "#f59e0b"
                            },
                            "Medium": {
                                "color": "#60a5fa",
                                "background": "rgba(59,130,246,0.15)",
                                "border": "#3b82f6"
                            }
                        }

                        current_priority = str(complaint["priority"])
                        priority_badge = priority_styles.get(
                            current_priority,
                            {
                                "color": "#cbd5e1",
                                "background": "rgba(148,163,184,0.15)",
                                "border": "#64748b"
                            }
                        )

                        st.markdown("**Priority**")

                        st.markdown(
                            f"""
                            <span style="
                                display: inline-block;
                                padding: 8px 18px;
                                border-radius: 20px;
                                color: {priority_badge['color']};
                                background: {priority_badge['background']};
                                border: 1px solid {priority_badge['border']};
                                font-weight: 800;
                                font-size: 14px;
                                letter-spacing: 0.4px;
                                box-shadow: 0 3px 10px rgba(0,0,0,0.18);
                            ">
                                {html.escape(current_priority)}
                            </span>
                            """,
                            unsafe_allow_html=True
                        )

                        st.write("**Submitted:**", complaint["created_at"])

                    with col2:

                        status_styles = {
                            "Submitted": {
                                "color": "#60a5fa",
                                "background": "rgba(59,130,246,0.15)",
                                "border": "#3b82f6"
                            },
                            "In Progress": {
                                "color": "#fbbf24",
                                "background": "rgba(245,158,11,0.15)",
                                "border": "#f59e0b"
                            },
                            "Resolved": {
                                "color": "#4ade80",
                                "background": "rgba(34,197,94,0.15)",
                                "border": "#22c55e"
                            },
                            "Rejected": {
                                "color": "#f87171",
                                "background": "rgba(239,68,68,0.15)",
                                "border": "#ef4444"
                            },
                            "Under Review": {
                                "color": "#c4b5fd",
                                "background": "rgba(139,92,246,0.15)",
                                "border": "#8b5cf6"
                            }
                        }

                        current_status = complaint["status"]
                        badge = status_styles.get(
                            current_status,
                            {
                                "color": "#cbd5e1",
                                "background": "rgba(148,163,184,0.15)",
                                "border": "#64748b"
                            }
                        )

                        st.markdown("**Complaint Status**")

                        st.markdown(
                            f"""
                            <span style="
                                display: inline-block;
                                padding: 8px 18px;
                                border-radius: 20px;
                                color: {badge['color']};
                                background: {badge['background']};
                                border: 1px solid {badge['border']};
                                font-weight: 800;
                                font-size: 14px;
                                letter-spacing: 0.4px;
                                box-shadow: 0 3px 10px rgba(0,0,0,0.18);
                            ">
                                {html.escape(current_status)}
                            </span>
                            """,
                            unsafe_allow_html=True
                        )
                        st.write(
                            "**Department:**",
                            complaint["department"]
                        )


                    st.divider()

                    st.markdown("### 📝 Complaint Description")

                    st.markdown(
                        f"""
                        <div style="
                            background: rgba(30, 41, 59, 0.75);
                            border: 1px solid #334155;
                            border-radius: 12px;
                            padding: 16px 18px;
                            margin-top: 8px;
                            color: #e2e8f0;
                            line-height: 1.7;
                            font-size: 15px;
                        ">
                            {html.escape(str(complaint["description"]))}
                        </div>
                        """,
                        unsafe_allow_html=True
                    )

                    st.divider()

                    st.markdown("### 📜 Complaint Status Timeline")

                    history = get_complaint_status_history(
                        complaint["id"]
                    )

                    if history:
                        for item in history:
                            st.write(
                                f"✓ {item['old_status']} → "
                                f"{item['new_status']}"
                            )
                            st.caption(item["changed_at"])
                    else:
                        st.info("No status changes recorded yet.")

                    # COMPLAINT FEEDBACK
                    if complaint["status"] == "Resolved":
                        existing_feedback = next(
                            (
                                item for item in student_feedback
                                if item["complaint_id"] == complaint["id"]
                            ),
                            None
                        )

                        st.divider()
                        st.subheader("⭐ Complaint Feedback")

                        if existing_feedback:
                            st.success(
                                "You have already submitted feedback."
                            )

                            st.write(
                                "**Your Rating:**",
                                "⭐" * existing_feedback["rating"]
                            )

                            st.write(
                                "**Your Feedback:**",
                                existing_feedback["feedback"] or "No comments"
                            )

                        else:
                            with st.form(
                                f"feedback_form_{complaint['id']}"
                            ):
                                rating = st.select_slider(
                                    "Rate the complaint resolution",
                                    options=[1, 2, 3, 4, 5],
                                    value=5
                                )

                                feedback_text = st.text_area(
                                    "Share your experience",
                                    placeholder="Tell us about the resolution..."
                                )

                                feedback_submit = st.form_submit_button(
                                    "Submit Feedback"
                                )

                            if feedback_submit:
                                success = submit_complaint_feedback(
                                    complaint["id"],
                                    student["register_number"],
                                    rating,
                                    feedback_text.strip()
                                )

                                if success:
                                    st.success(
                                        "Thank you for your feedback!"
                                    )
                                    st.rerun()
                                else:
                                    st.error(
                                        "Feedback could not be submitted. "
                                        "Please try again."
                                    )

        else:
            st.markdown(
                """
                <div style="
                    background: linear-gradient(
                        135deg,
                        rgba(30, 58, 138, 0.35),
                        rgba(49, 46, 129, 0.35)
                    );
                    border: 1px solid #475569;
                    border-radius: 16px;
                    padding: 28px 20px;
                    text-align: center;
                    margin: 12px 0;
                ">
                    <div style="font-size: 38px;">📭</div>
                    <div style="
                        color: #f8fafc;
                        font-size: 19px;
                        font-weight: 800;
                        margin: 10px 0;
                    ">
                        No Complaints Yet
                    </div>
                    <div style="
                        color: #cbd5e1;
                        font-size: 14px;
                        line-height: 1.6;
                    ">
                        You haven't submitted any campus complaints.
                        Once you submit one, its status and updates
                        will appear here.
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )



        st.divider()

        st.markdown(
            """
            <div style="
                background: rgba(30, 41, 59, 0.65);
                border: 1px solid #334155;
                border-radius: 14px;
                padding: 16px 18px;
                margin: 8px 0 12px 0;
            ">
                <div style="
                    color: #f8fafc;
                    font-size: 16px;
                    font-weight: 800;
                ">
                    🔐 End Your Session
                </div>
                <div style="
                    color: #cbd5e1;
                    font-size: 13px;
                    margin-top: 5px;
                ">
                    Log out securely when you finish using the Student Portal.
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

        if st.button(
            "🚪 Student Logout",
            use_container_width=True,
            key="student_logout_button"
        ):
            st.session_state.student_authenticated = False
            st.session_state.student_user = None
            st.success("You have been logged out successfully.")
            st.rerun()



    # Student Login and Registration
    else:
        st.markdown(
            """
            <div style="
                background: linear-gradient(
                    135deg,
                    rgba(30, 58, 138, 0.65),
                    rgba(49, 46, 129, 0.65)
                );
                border: 1px solid #4f65a5;
                border-radius: 16px;
                padding: 24px;
                margin: 8px 0 20px 0;
            ">
                <div style="
                    font-size: 25px;
                    font-weight: 800;
                    color: #ffffff;
                ">
                    🎓 Welcome to the Student Portal
                </div>
                <div style="
                    color: #dbeafe;
                    font-size: 14px;
                    line-height: 1.7;
                    margin-top: 8px;
                ">
                    Submit campus complaints, monitor resolution progress,
                    receive important status updates, and share feedback.
                    New students can register to access these features.
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

        login_tab, register_tab = st.tabs(

            ["🔐 Student Login", "📝 Create Account"]
        )

        with login_tab:
            st.caption("Sign in using your registered college register number and password.")

            with st.form("student_login_form"):

                register_number = st.text_input(
                    "Register Number",
                    placeholder="Enter your college register number"
                )

                password = st.text_input(
                    "Password",
                    type="password",
                    placeholder="Enter your account password"
                )


                login_clicked = st.form_submit_button(
                    "🔐 Sign In to Student Portal",
                    use_container_width=True
                )

            if login_clicked:
                if not register_number.strip() or not password:
                    st.error(
                        "Please enter your register number and password."
                    )
                else:
                    student = authenticate_user(
                        register_number.strip(),
                        password
                    )

                    if student and student.get("role") == "student":
                        st.session_state.admin_authenticated = False
                        st.session_state.student_authenticated = True
                        st.session_state.student_user = student
                        st.success("Student login successful!")
                        st.rerun()

                    elif student:
                        st.error(
                            "Access denied. Student account required."
                        )
                    else:
                        st.error(
                            "Invalid register number or password."
                        )


        with register_tab:
            st.markdown(
                """
                <div style="
                    background: rgba(30, 41, 59, 0.65);
                    border: 1px solid #475569;
                    border-radius: 12px;
                    padding: 15px 18px;
                    margin-bottom: 14px;
                ">
                    <div style="
                        color: #93c5fd;
                        font-size: 15px;
                        font-weight: 800;
                    ">
                        📝 Create Your Student Account
                    </div>
                    <div style="
                        color: #cbd5e1;
                        font-size: 13px;
                        line-height: 1.7;
                        margin-top: 6px;
                    ">
                       New to the portal? Register with your student details
                        to start tracking campus complaints and receiving
                        important status updates.
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )

            with st.form("student_registration_form"):
                st.markdown("#### 👤 Personal Information")
                st.caption("Provide your basic student information accurately.")


                name_col, register_col = st.columns(2)

                with name_col:
                    full_name = st.text_input(
                        "Full Name",
                        placeholder="Enter your full name"
                    )

                with register_col:
                    new_register_number = st.text_input(
                        "Register Number",
                        placeholder="Enter your college register number"
                    )


                department = st.selectbox(
                    "Department",
                    [
                        "CSE",
                        "AI & ML",
                        "AI & Data Science",
                        "Information Technology",
                        "Cyber Security",
                        "ECE",
                        "EEE",
                        "Electrical and Computer Engineering",
                        "Mechanical",
                        "Mechatronics",
                        "Automobile",
                        "Civil",
                        "Biomedical",
                        "Biotechnology",
                        "Chemical",
                        "Food Technology",
                        "Agricultural Engineering",
                        "Aeronautical",
                        "Aerospace",
                        "Petroleum",
                        "Mining",
                        "Marine",
                        "Textile Technology",
                        "Production Engineering",
                        "Industrial Engineering",
                        "Environmental Engineering",
                        "Instrumentation and Control Engineering",
                        "Other"
                    ],
                    help="Select your current engineering department."
                )

                st.divider()
                st.markdown("#### 🔐 Account Security")
                st.caption("Choose a strong password to keep your student account secure.")

                password_col, confirm_col = st.columns(2)

                with password_col:
                    new_password = st.text_input(
                        "Create Password",
                        type="password",
                        placeholder="Create a secure password"
                    )

                    st.caption(
                        "Minimum 8 characters, uppercase, lowercase, "
                        "number, and special character."
                    )

                with confirm_col:
                    confirm_password = st.text_input(
                        "Confirm Password",
                        type="password",
                        placeholder="Re-enter your password"
                    )

                register_clicked = st.form_submit_button(
                    "🚀 Create Student Account",
                    use_container_width=True,
                    type="primary"
                )

            if register_clicked:
                if not full_name.strip() or not new_register_number.strip():
                    st.error("Please complete all required fields.")

                elif not validate_password(new_password)[0]:
                    st.error(validate_password(new_password)[1])

                elif new_password != confirm_password:
                    st.error("Passwords do not match.")

                else:
                    try:
                        register_student(
                            full_name.strip(),
                            new_register_number.strip(),
                            department,
                            new_password
                        )

                        st.success(
                            "Registration successful! Please log in."
                        )

                    except Exception as error:
                        if "UNIQUE constraint failed" in str(error):
                            st.error(
                                "This register number is already registered."
                            )
                        else:
                            st.error(
                                f"Registration failed: {error}"
                            )



# ==========================================
# STUDENT COMPLAINT SUBMISSION
# ==========================================

if page == "Submit Complaint":

    st.markdown(
        '<div class="main-title">🎓 Smart Campus Complaint System</div>',
        unsafe_allow_html=True
    )

    st.write("AI-powered campus issue reporting system.")
    st.divider()

    st.subheader("📝 Submit a Campus Complaint")

        # Require student login before submitting complaints
    if not st.session_state.student_authenticated or not st.session_state.student_user:
        st.warning("Please log in to your student account first.")
        st.info("Open Student Portal from the sidebar to log in.")
        st.stop()

    student = st.session_state.student_user


    # PREMIUM STUDENT INFORMATION CARD
    with st.container(border=True):
        st.caption("👤 STUDENT INFORMATION")

        info_col1, info_col2 = st.columns(2)

        with info_col1:
            st.markdown("**Student Name**")
            st.markdown(f"### {student['full_name']}")

        with info_col2:
            st.markdown("**Department**")
            st.markdown(f"### {student['department']}")

    # PREMIUM COMPLAINT DETAILS CARD
    with st.container(border=True):
        st.markdown("### 📝 Complaint Details")
        st.caption(
            "Provide clear information so campus staff can resolve your issue."
        )

        with st.form("complaint_form"):
            title = st.text_input(
                "Complaint Title",
                placeholder="e.g., Wi-Fi not working in CSE block",
                help="Enter a short and clear title for your complaint."
            )

            description = st.text_area(
                "Complaint Description",
                placeholder=(
                    "Describe the issue in detail...\n"
                    "Where did it happen?\n"
                    "When did you notice it?\n"
                    "How is it affecting your work?"
                ),
                height=180,
                help="Provide enough details so campus staff can understand the issue."
            )

            submitted = st.form_submit_button(
                "🚀 Submit Complaint",
                use_container_width=True
            )


    if submitted:

        if not title.strip():
            st.error("Please enter a complaint title.")

        elif not description.strip():
            st.error("Please enter a complaint description.")

        else:

            try:
                category, confidence = predict_category(
                    title + " " + description
                )

                if confidence < 70:
                    st.warning(
                        f"AI confidence is low ({confidence}%). "
                        "Please review this complaint category."
                    )

                text = (title + " " + description).lower()


                urgent_words = [
                    "fire",
                    "electric shock",
                    "sparking",
                    "exposed wire",
                    "flood",
                    "emergency",
                    "dangerous"
                ]


                high_words = [
                    "not working",
                    "broken",
                    "no water",
                    "no drinking water",
                    "drinking water unavailable",
                    "no electricity",
                    "unavailable",
                    "damaged",
                    "water supply stopped",
                    "water shortage"
                ]


                if any(word in text for word in urgent_words):
                    priority = "Critical"

                elif any(word in text for word in high_words):
                    priority = "High"

                else:
                    priority = "Medium"

                complaint_id = add_complaint(
                    student["full_name"],
                    student["department"],
                    title,
                    description,
                    category,
                    priority,
                    confidence,
                    student["register_number"]
                )

                # PREMIUM COMPLAINT SUBMISSION RECEIPT
                with st.container(border=True):

                    st.success(
                        "🎉 Complaint submitted successfully!"
                    )

                    st.markdown("### 📋 Submission Receipt")

                    st.caption(
                        "Your complaint has been recorded in the campus system."
                    )

                    col1, col2 = st.columns(2)

                    with col1:
                        st.metric("Complaint ID", complaint_id)
                        st.metric("AI Category", category)

                    with col2:
                        st.metric("Priority", priority)
                        st.metric(
                            "AI Confidence",
                            f"{confidence}%"
                        )

                    st.divider()

                    st.info(
                        "You can track your complaint status "
                        "from the Student Portal."
                    )

            except Exception as error:
                st.error(f"Error: {error}")


# ==========================================
# ADMIN DASHBOARD
# ==========================================

elif page == "Admin Dashboard":

    st.title("📊 Admin Dashboard")
    st.caption(
        "Monitor campus complaints, review student feedback, "
        "manage notifications, and track resolution progress."
    )

    # ==========================================
    # STUDENT FEEDBACK MANAGEMENT
    # ==========================================

    st.divider()
    st.subheader("⭐ Student Feedback Management")

    all_feedback = get_all_complaint_feedback()

    if all_feedback:
        total_feedback = len(all_feedback)

        average_rating = sum(
            item["rating"] for item in all_feedback
        ) / total_feedback

        col1, col2 = st.columns(2)

        col1.metric("Total Feedback", total_feedback)
        col2.metric("Average Rating", f"{average_rating:.2f} / 5")

        st.divider()
        st.markdown("### ⭐ Rating Distribution")

        for rating in range(5, 0, -1):
            count = sum(
                1 for item in all_feedback
                if item["rating"] == rating
            )

            st.progress(
                count / total_feedback,
                text=f"{'⭐' * rating} — {count} responses"
            )

        st.divider()
        st.markdown("### 💬 Student Comments")

        for item in all_feedback:
            with st.expander(
                f"Complaint #{item['complaint_id']} - "
                f"{item['full_name'] or item['register_number']}"
            ):
                st.write("**Student:**", item["full_name"] or "Unknown")
                st.write("**Register Number:**", item["register_number"])
                st.write("**Complaint:**", item["title"] or "Unknown")
                st.write("**Rating:**", "⭐" * item["rating"])
                st.write("**Feedback:**", item["feedback"] or "No comments")
                st.caption(item["created_at"])

    else:
        st.info("No student feedback submitted yet.")


    # ==========================================
    # ADMIN NOTIFICATION MANAGEMENT
    # ==========================================

    st.divider()
    st.subheader("🔔 Student Notification Management")

    admin_notifications = get_all_notifications()

    if admin_notifications:
        total_notifications = len(admin_notifications)
        read_notifications = sum(
            1 for n in admin_notifications if n["is_read"]
        )
        unread_notifications = total_notifications - read_notifications

        col1, col2, col3 = st.columns(3)

        col1.metric("Total Notifications", total_notifications)
        col2.metric("Read", read_notifications)
        col3.metric("Unread", unread_notifications)

        st.divider()

        for notification in admin_notifications:
            with st.expander(
                f"🔔 Notification #{notification['id']} - "
                f"{notification['register_number']} "
                f"{'✅ Read' if notification['is_read'] else '🟠 Unread'}"
            ):
                st.write("**Student:**", notification["full_name"] or "Unknown")
                st.write("**Register Number:**", notification["register_number"])
                st.write("**Complaint ID:**", notification["complaint_id"])
                st.write("**Message:**", notification["message"])
                st.write("**Date:**", notification["created_at"])

                if notification["is_read"]:
                    st.success("Read by student")
                else:
                    st.warning("Not yet read")
    else:
        st.info("No student notifications available.")

    complaints = get_all_complaints()
    statistics = get_complaint_statistics()


    # Analytics Date Range Filter
    st.divider()
    st.subheader("📅 Analytics Date Range Filter")

    st.caption(
        "Select a start date, end date, or both to filter "
        "complaint analytics for a specific period."
    )

    analytics_col1, analytics_col2 = st.columns(2)

    with analytics_col1:
        analytics_start_date = st.date_input(
            "Analytics Start Date",
            value=None,
            key="analytics_start_date"
        )

    with analytics_col2:
        analytics_end_date = st.date_input(
            "Analytics End Date",
            value=None,
            key="analytics_end_date"
        )

    if (
        analytics_start_date
        and analytics_end_date
        and analytics_start_date > analytics_end_date
    ):
        st.error("Analytics start date cannot be later than end date.")
        analytics_complaints = []
    else:
        analytics_complaints = complaints.copy()

        if analytics_start_date:
            analytics_complaints = [
                c for c in analytics_complaints
                if c.get("created_at")
                and datetime.strptime(
                    c["created_at"][:10], "%Y-%m-%d"
                ).date() >= analytics_start_date
            ]

        if analytics_end_date:
            analytics_complaints = [
                c for c in analytics_complaints
                if c.get("created_at")
                and datetime.strptime(
                    c["created_at"][:10], "%Y-%m-%d"
                ).date() <= analytics_end_date
            ]

    st.metric(
        "Complaints Matching Date Range",
        len(analytics_complaints)
    )


    # Calculate analytics using filtered complaints
    analytics_statistics = {
        "total": len(analytics_complaints),
        "submitted": sum(
            1 for c in analytics_complaints
            if c["status"] == "Submitted"
        ),
        "in_progress": sum(
            1 for c in analytics_complaints
            if c["status"] == "In Progress"
        ),
        "resolved": sum(
            1 for c in analytics_complaints
            if c["status"] == "Resolved"
        )
    }

    if analytics_complaints:
        analytics_df = pd.DataFrame(analytics_complaints)

        analytics_category_data = (
            analytics_df.groupby("category")
            .size().reset_index(name="count")
            .to_dict("records")
        )

        analytics_priority_data = (
            analytics_df.groupby("priority")
            .size().reset_index(name="count")
            .to_dict("records")
        )

        analytics_department_data = (
            analytics_df.groupby("department")
            .size().reset_index(name="count")
            .to_dict("records")
        )
    else:
        analytics_category_data = []
        analytics_priority_data = []
        analytics_department_data = []

    # Keep resolution records only for filtered complaints
    analytics_complaint_ids = {
        c["id"] for c in analytics_complaints
    }

    analytics_resolution_data = [
        item for item in get_complaint_resolution_times()
        if item["complaint_id"] in analytics_complaint_ids
    ]


    # Combined Analytics Summary Report
    st.divider()
    st.subheader("📊 Analytics Summary Report")

    all_feedback = get_all_complaint_feedback()

    total_complaints = analytics_statistics["total"]
    resolved_complaints = analytics_statistics["resolved"]

    resolution_rate = (
        resolved_complaints / total_complaints * 100
        if total_complaints > 0 else 0
    )

    total_feedback = len(all_feedback)

    average_rating = (
        sum(item["rating"] for item in all_feedback) / total_feedback
        if total_feedback > 0 else 0
    )

    summary_data = [
        {"Metric": "Total Complaints", "Value": total_complaints},
        {"Metric": "Submitted Complaints", "Value": analytics_statistics["submitted"]},
        {"Metric": "In Progress Complaints", "Value": analytics_statistics["in_progress"]},
        {"Metric": "Resolved Complaints", "Value": resolved_complaints},
        {"Metric": "Resolution Rate", "Value": f"{resolution_rate:.1f}%"},
        {"Metric": "Total Student Feedback", "Value": total_feedback},
        {
            "Metric": "Average Feedback Rating",
            "Value": f"{average_rating:.2f} / 5" if total_feedback else "No ratings yet"
        }
    ]

    summary_df = pd.DataFrame(summary_data)
    summary_df["Value"] = summary_df["Value"].astype(str)

    st.dataframe(
        summary_df,
        use_container_width=True,
        hide_index=True
    )

    st.caption("Download this report to keep an offline copy of the analytics.")

    summary_csv = summary_df.to_csv(index=False).encode("utf-8")

    st.download_button(
        label="📥 Download Analytics Summary",
        data=summary_csv,
        file_name="smart_campus_analytics_summary.csv",
        mime="text/csv",
        use_container_width=True
    )


    # Complaint Resolution Performance Chart
    st.divider()
    st.subheader("📊 Complaint Resolution Performance")
    st.caption(
    "Compare submitted, ongoing, and resolved complaints "
    "within the selected date range."
    )

    status_data = {
        "Status": ["Submitted", "In Progress", "Resolved"],
        "Count": [
            analytics_statistics["submitted"],
            analytics_statistics["in_progress"],
            analytics_statistics["resolved"]
        ]
    }

    status_df = pd.DataFrame(status_data)

    st.bar_chart(
        status_df.set_index("Status"),
        y="Count"
    )


    # Complaint Category Distribution
    st.divider()
    st.subheader("📊 Complaint Category Distribution")
    st.caption(
        "View how campus complaints are distributed across "
        "different issue categories."
    )

    category_data = analytics_category_data
    if category_data:
        category_df = pd.DataFrame(category_data)

        category_df = category_df.rename(columns={
            "category": "Category",
            "count": "Count"
        })

        st.bar_chart(
            category_df.set_index("Category"),
            y="Count"
        )
    else:
        st.info("No category data available.")



    # Complaint Priority Distribution
    st.divider()
    st.subheader("🚦 Complaint Priority Distribution")

    st.caption(
        "Understand the distribution of campus complaints "
        "by urgency level: Critical, High, and Medium."
    )

    priority_data = analytics_priority_data

    if priority_data:
        priority_df = pd.DataFrame(priority_data)

        priority_df = priority_df.rename(columns={
            "priority": "Priority",
            "count": "Count"
        })

        st.plotly_chart(
            px.pie(
                priority_df,
                names="Priority",
                values="Count",
                title="Complaints by Priority",
                hole=0.4
            ),
            use_container_width=True
        )
    else:
        st.info("No priority data available.")


    # Complaint Resolution Time Analytics
    st.divider()
    st.subheader("⏱️ Complaint Resolution Time Analytics")

    st.caption(
    "Track how long resolved complaints take to complete "
    "and review individual resolution times."
    )

    resolution_data = analytics_resolution_data

    if resolution_data:
        resolution_df = pd.DataFrame(resolution_data)

        st.metric(
            "Average Resolution Time",
            f"{resolution_df['resolution_hours'].mean():.2f} hours"
        )

        st.bar_chart(
            resolution_df.set_index("complaint_id")[
                ["resolution_hours"]
            ],
            y="resolution_hours"
        )

        st.dataframe(
            resolution_df,
            width="stretch",
            hide_index=True
        )
    else:
        st.info("No resolved complaint history available yet.")


    # Admin Dashboard Performance Insights
    st.divider()
    st.subheader("💡 Admin Performance Insights")

    st.caption(
        "Review unresolved complaints, identify departments "
        "with the most reports, and monitor student satisfaction."
    )

    department_data = analytics_department_data
    priority_data = analytics_priority_data
    feedback_data = get_all_complaint_feedback()

    unresolved = (
        analytics_statistics["submitted"]
        + analytics_statistics["in_progress"]
    )

    insight_col1, insight_col2 = st.columns(2)

    with insight_col1:
        st.metric("Unresolved Complaints", unresolved)

        if department_data:
            top_department = max(
                department_data,
                key=lambda item: item["count"]
            )
            st.info(
                f"🏢 Most complaints: {top_department['department']} "
                f"({top_department['count']} complaints)"
            )
        else:
            st.info("No department data available.")

    with insight_col2:
        if priority_data:
            highest_priority = max(
                priority_data,
                key=lambda item: item["count"]
            )
            st.metric(
                "Most Reported Priority",
                highest_priority["priority"]
            )
        else:
            st.info("No priority data available.")

        if feedback_data:
            average_feedback = sum(
                item["rating"] for item in feedback_data
            ) / len(feedback_data)

            st.metric(
                "Average Student Rating",
                f"{average_feedback:.2f} / 5"
            )
        else:
            st.metric("Average Student Rating", "No ratings yet")


    # Complaint Status Overview
    st.divider()
    st.subheader("📌 Complaint Status Overview")

    st.caption(
        "Visualize the overall distribution of submitted, "
        "ongoing, and resolved campus complaints."
    )

    status_counts = {
        "Submitted": analytics_statistics["submitted"],
        "In Progress": analytics_statistics["in_progress"],
        "Resolved": analytics_statistics["resolved"]
    }

    status_total = sum(status_counts.values())

    if status_total > 0:
        status_overview_df = pd.DataFrame(
            list(status_counts.items()),
            columns=["Status", "Complaints"]
        )

        st.plotly_chart(
            px.pie(
                status_overview_df,
                names="Status",
                values="Complaints",
                title="Overall Complaint Status",
                hole=0.45
            ),
            width="stretch"
        )
    else:
        st.info("No complaint status data available.")


    # ==========================================
    # DOWNLOAD COMPLAINT REPORT
    # ==========================================

    st.subheader("📥 Download Complaint Reports")

    if complaints:
        st.metric("Available Complaint Records", len(complaints))

        report_df = pd.DataFrame(complaints)

        csv_data = report_df.to_csv(index=False).encode("utf-8")

        st.download_button(
            label="📥 Download Complaints CSV",
            data=csv_data,
            file_name="smart_campus_complaint_report.csv",
            mime="text/csv",
            use_container_width=True
        )

    else:
        st.info("No complaints available to download.")

    st.divider()


    # Dashboard statistics

    st.subheader("📊 Complaint Overview")

    st.caption(
        "Get a quick summary of total complaints, current progress, "
        "completed resolutions, and overall resolution performance."
    )

    total = statistics["total"]
    resolved = statistics["resolved"]

    resolution_rate = (
        (resolved / total) * 100
        if total > 0
        else 0
    )

    col1, col2, col3, col4, col5 = st.columns(5)

    col1.metric(
        "Total Complaints",
        total
    )

    col2.metric(
        "Submitted",
        statistics["submitted"]
    )

    col3.metric(
        "In Progress",
        statistics["in_progress"]
    )

    col4.metric(
        "Resolved",
        resolved
    )

    col5.metric(
        "Resolution Rate",
        f"{resolution_rate:.1f}%"
    )

    st.divider()


    # ==========================================
    # DEPARTMENT-WISE COMPLAINT ANALYTICS
    # ==========================================

    st.divider()
    st.subheader("🏫 Department-wise Complaint Analytics")

    st.caption(
        "Identify which departments report the highest number "
        "of campus complaints and compare department-wise activity."
    )

    department_data = get_complaints_by_department()

    if department_data:
        department_names = [
            item["department"] for item in department_data
        ]

        department_counts = [
            item["count"] for item in department_data
        ]

        department_df = pd.DataFrame({
            "Department": department_names,
            "Complaints": department_counts
        })

        st.bar_chart(
            department_df.set_index("Department")
        )

    else:
        st.info("No department complaint data available.")

    # ==========================================
    # PRIORITY-WISE COMPLAINT ANALYTICS
    # ==========================================

    st.divider()
    st.subheader("🚦 Priority-wise Complaint Analytics")

    st.caption(
        "Analyze the distribution of complaints by urgency "
        "level to help administrators prioritize campus issues."
    )

    priority_data = get_complaints_by_priority()

    if priority_data:
        priority_df = pd.DataFrame(priority_data)

        priority_df = priority_df.rename(columns={
            "priority": "Priority",
            "count": "Complaints"
        })

        st.bar_chart(
            priority_df.set_index("Priority")
        )

    else:
        st.info("No priority complaint data available.")

    # ==========================================
    # DAILY COMPLAINT TREND ANALYTICS
    # ==========================================

    st.divider()
    st.subheader("📈 Daily Complaint Submission Trends")

    st.caption(
        "Track daily complaint submissions over time to identify "
        "reporting patterns and changes in campus activity."
    )

    trend_data = get_complaint_trends()

    if trend_data:
        trend_df = pd.DataFrame(trend_data)

        trend_df = trend_df.rename(columns={
            "complaint_date": "Date",
            "count": "Complaints"
        })

        trend_df["Date"] = pd.to_datetime(trend_df["Date"])

        trend_df = trend_df.set_index("Date")

        st.line_chart(trend_df)

    else:
        st.info("No complaint trend data available.")

    # ==========================================
    # AI CONFIDENCE & MANUAL REVIEW PANEL
    # ==========================================

    st.subheader("🤖 AI Prediction Manual Review")

    st.caption(
        "Review complaints with lower AI prediction confidence, "
        "verify the suggested category, and correct it when necessary."
    )

    review_complaints = get_complaints_requiring_review()

    st.metric(
        "Complaints Requiring Review",
        len(review_complaints)
    )

    if review_complaints:

        st.warning(
            "Manual verification is required for these complaints. "
            "Please review the AI-predicted category before confirming."
        )

        for complaint in review_complaints:

            with st.expander(
                f"🔍 Complaint #{complaint['id']} - "
                f"{complaint['title']} "
                f"({complaint['confidence']}% confidence)"
            ):

                st.write(
                    "**Description:**",
                    complaint["description"]
                )

                st.write(
                    "**AI Predicted Category:**",
                    complaint["category"]
                )

                st.write(
                    "**AI Confidence:**",
                    f"{complaint['confidence']}%"
                )

                with st.form(
                    f"review_form_{complaint['id']}"
                ):

                    corrected_category = st.selectbox(
                        "Select the correct complaint category",
                        [
                            "Wi-Fi",
                            "Electrical",
                            "Laboratory",
                            "Water",
                            "Cleanliness"
                        ],
                        index=[
                            "Wi-Fi",
                            "Electrical",
                            "Laboratory",
                            "Water",
                            "Cleanliness"
                        ].index(complaint["category"])
                    )

                    review_clicked = st.form_submit_button(
                        "✅ Confirm & Save Category",
                        use_container_width=True,
                        type="primary"
                    )

                if review_clicked:

                    try:

                        correct_complaint_category(
                            complaint["id"],
                            corrected_category
                        )

                        st.success(
                            "✅ Category verified and saved successfully!"
                        )

                        st.rerun()

                    except Exception as error:

                        st.error(
                            f"Review failed: {error}"
                        )

    else:

        st.success(
            "✅ All caught up! No complaints are currently "
            "waiting for manual category verification."
        )

        st.caption(
            "New complaints flagged for manual review will "
            "appear here automatically."
        )

    st.divider()


    # Complaint filters

    st.subheader("📋 All Complaints")

    st.caption(
    "Browse all campus complaints, filter records by category, "
    "priority, status, and submission date, and review individual cases."
    )

    category_options = ["All"] + sorted({
        str(c.get("category", ""))
        for c in complaints
        if c.get("category")
    })

    priority_options = ["All"] + sorted({
        str(c.get("priority", ""))
        for c in complaints
        if c.get("priority")
    })

    status_options = ["All", "Submitted", "In Progress", "Resolved"]

    st.caption(
    "Use the filters below to narrow the complaint list. "
    "Choose 'All' to include every available option."
    )

    filter1, filter2, filter3 = st.columns(3)

    with filter1:
        selected_category = st.selectbox(
            "Filter by Category",
            category_options
        )

    with filter2:
        selected_priority = st.selectbox(
            "Filter by Priority",
            priority_options
        )

    with filter3:
        selected_status = st.selectbox(
            "Filter by Status",
            status_options
        )

    # Date range filter
    st.subheader("📅 Filter by Complaint Date")

    st.caption(
    "Choose a start date, end date, or both to view complaints "
    "submitted within a specific date range."
    )

    date_col1, date_col2 = st.columns(2)

    with date_col1:
        start_date = st.date_input(
            "Start Date",
            value=None,
            key="complaint_start_date"
        )

    with date_col2:
        end_date = st.date_input(
            "End Date",
            value=None,
            key="complaint_end_date"
        )

    filtered = complaints

    if selected_category != "All":
        filtered = [
            c for c in filtered
            if c.get("category") == selected_category
        ]

    if selected_priority != "All":
        filtered = [
            c for c in filtered
            if c.get("priority") == selected_priority
        ]

    if selected_status != "All":
        filtered = [
            c for c in filtered
            if c.get("status") == selected_status
        ]

    # Apply date range filter
    if start_date and end_date and start_date > end_date:
        st.error("Start date cannot be later than end date.")
        filtered = []

    else:
        if start_date:
            filtered = [
                c for c in filtered
                if c.get("created_at")
                and datetime.strptime(
                    c["created_at"][:10], "%Y-%m-%d"
                ).date() >= start_date
            ]

        if end_date:
            filtered = [
                c for c in filtered
                if c.get("created_at")
                and datetime.strptime(
                    c["created_at"][:10], "%Y-%m-%d"
                ).date() <= end_date
            ]

    st.metric(
        "Matching Complaints",
        len(filtered)
    )


    # ==========================================
    # DOWNLOAD FILTERED COMPLAINT REPORT
    # ==========================================

    st.subheader("📥 Export Filtered Complaints")

    st.caption(
        "Download the complaints matching your selected filters "
        "in CSV, PDF, or Excel format for offline analysis and record keeping."
    )

    if filtered:
        filtered_df = pd.DataFrame(filtered)

        filtered_csv = filtered_df.to_csv(
            index=False
        ).encode("utf-8")

        st.download_button(
            label="Download Filtered CSV",
            data=filtered_csv,
            file_name="filtered_complaint_report.csv",
            mime="text/csv",
            use_container_width=True
        )
        pdf_data = generate_complaint_pdf(filtered)

        st.download_button(
            label="📄 Download PDF Report",
            data=pdf_data,
            file_name="smart_campus_complaint_report.pdf",
            mime="application/pdf",
            use_container_width=True
        )
        # Excel Report Download
        excel_data = generate_complaint_excel(filtered)

        st.download_button(
            label="📊 Download Excel Report",
            data=excel_data,
            file_name="smart_campus_complaint_report.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True
        )
    else:
        st.info("No filtered complaints available for export.")

    if filtered:

        display_columns = [
            "id",
            "student_name",
            "department",
            "title",
            "description",
            "category",
            "priority",
            "status",
            "created_at"
        ]

        table_data = [
            {
                key: complaint.get(key)
                for key in display_columns
                if key in complaint
            }
            for complaint in filtered
        ]

        st.caption(
            "Review the matching complaint records below, including "
            "student details, category, priority, status, and submission date."
        )

        st.dataframe(
            table_data,
            use_container_width=True,
            hide_index=True
        )

    else:
        st.info("No complaints found for the selected filters.")

    st.divider()

    # Update complaint status

    st.subheader("🔄 Update Complaint Status")

    st.caption(
        "Select a complaint and update its progress as it moves "
        "from submission to ongoing work or final resolution. "
        "Students will receive a notification when the status changes."
    )

    if complaints:

        complaint_lookup = {
            complaint["id"]: complaint
            for complaint in complaints
        }

        selected_id = st.selectbox(
            "Select Complaint",
            list(complaint_lookup.keys()),
            format_func=lambda complaint_id: (
                f"#{complaint_id} - "
                f"{complaint_lookup[complaint_id].get('title', 'Complaint')}"
            )
        )

        selected_complaint = complaint_lookup[selected_id]

        st.write(
            "Current status:",
            selected_complaint.get("status", "Unknown")
        )

        with st.form("update_status_form"):

            new_status = st.selectbox(
                "Choose New Status",
                ["Submitted", "In Progress", "Resolved"]
            )

            update_clicked = st.form_submit_button(
                "Update Status",
                use_container_width=True
            )

        if update_clicked:

            try:
                update_complaint_status(
                    selected_id,
                    new_status
                )

                st.success(
                    f"Complaint #{selected_id} status updated to {new_status}."
                )

                st.rerun()

            except Exception as error:
                st.error(f"Unable to update status: {error}")

    else:
        st.info("No complaints have been submitted yet.")

    st.divider()

    # Analytics

    st.subheader("📈 Complaint Analytics")

    st.caption(
        "Explore visual insights into campus complaints by category "
        "and priority to identify common issues and urgent concerns."
    )

    if complaints:

        chart_col1, chart_col2 = st.columns(2)

        category_counts = Counter(
            c.get("category", "Unknown")
            for c in complaints
        )

        priority_counts = Counter(
            c.get("priority", "Unknown")
            for c in complaints
        )

        with chart_col1:

            fig_category = px.pie(
                names=list(category_counts.keys()),
                values=list(category_counts.values()),
                title="Complaints by Category",
                hole=0.4
            )

            st.plotly_chart(
                fig_category,
                use_container_width=True
            )

        with chart_col2:

            fig_priority = px.bar(
                x=list(priority_counts.keys()),
                y=list(priority_counts.values()),
                title="Complaints by Priority",
                labels={
                    "x": "Priority",
                    "y": "Number of Complaints"
                }
            )

            st.plotly_chart(
                fig_priority,
                use_container_width=True
            )

    else:
        st.info("Analytics will appear after complaints are submitted.")


# ==========================================
# ABOUT PROJECT
# ==========================================

elif page == "About Project":

    st.title("ℹ️ About the System")

    st.caption(
        "An intelligent platform for reporting, tracking, and "
        "managing campus complaints with AI-powered assistance."
    )

    st.write("""
    The AI-Powered Smart Campus Complaint Management System
    is a centralized platform that simplifies campus issue
    reporting, automates complaint categorization using Natural
    Language Processing, and helps administrators monitor
    resolution progress efficiently.


    **Main Features**

    - AI-powered complaint category prediction using NLP
    - Automatic complaint priority assignment
    - Secure student registration and authentication
    - Centralized complaint submission and tracking
    - Admin dashboard for complaint management
    - Real-time complaint status notifications
    - Student feedback and satisfaction tracking
    - Complaint analytics and downloadable reports
    - Manual review of low-confidence AI predictions

    **Technologies Used**

    - Python – Core application programming
    - Streamlit – Interactive web application interface
    - NLTK Naive Bayes – AI-based complaint classification
    - SQLite – Database management and storage
    - Plotly – Interactive data visualization
    - Pandas – Data processing and report generation
    """)

    st.subheader("🎯 Project Objectives")

    st.write(
        "- Simplify the campus complaint reporting process.\n"
        "- Reduce manual effort through AI-based categorization.\n"
        "- Help administrators prioritize important complaints.\n"
        "- Improve transparency through complaint status tracking.\n"
        "- Support data-driven decisions using analytics."
    )

    st.subheader("🔄 Project Workflow")

    st.write(
        "1. Student registers and logs into the portal.\n"
        "2. Student submits a campus complaint.\n"
        "3. AI predicts the complaint category and estimates prediction confidence.\n"
        "4. The system assigns a priority level.\n"
        "5. Administrator reviews and manages the complaint.\n"
        "6. Student receives status notifications.\n"
        "7. Resolved complaints can receive student feedback."
    )

st.divider()

st.caption(
    "Smart Campus Complaint Management System | College Mini Project"
)
