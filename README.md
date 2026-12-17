# AI-Powered Smart Campus Complaint Management System

An AI-powered campus complaint management application developed using Python and Streamlit. The system helps students report campus issues, automatically classifies complaints using Natural Language Processing (NLP), and enables administrators to manage, track, and resolve complaints efficiently.

## 1. Project Overview

The Smart Campus Complaint Management System provides a centralized platform for managing student complaints related to campus facilities and services.

Students can register, log in, submit complaints, track their status, receive notifications, and provide feedback after resolution.

Administrators can review complaints, manage priorities, update complaint statuses, monitor analytics, and review AI predictions.

## 2. Main Features

### Student Portal
- Student registration and secure login.
- Student profile management.
- Profile photo upload.
- Complaint submission.
- Personal complaint history.
- Complaint status tracking and timeline.
- Notification centre.
- Individual and bulk notification management.
- Feedback submission after complaint resolution.

### AI-Based Complaint Classification
- Naive Bayes classification using NLTK.
- Automatic complaint category prediction.
- Automatic confidence calculation.
- Five supported categories:
  - Wi-Fi
  - Electrical
  - Laboratory
  - Water
  - Cleanliness
- Low-confidence prediction warnings.
- Administrator manual review and category correction.

### Admin Dashboard
- Complaint overview and management.
- Complaint status updates.
- Student feedback management.
- Notification management.
- AI prediction review.
- Category and priority filters.
- Date-based complaint filtering.
- Department analytics.
- Resolution analytics.
- Charts and visual reports.
- Excel and PDF report export.

### Security Features
- PBKDF2-HMAC-SHA256 password hashing.
- Random salt for password protection.
- Password strength validation.
- Duplicate student registration prevention.
- Inactive account authentication protection.
- Separate student and administrator login flows.
- Student-specific complaint access.

### Complaint Management
- Automatic complaint ID generation.
- AI-based category prediction.
- Complaint priority management.
- Complaint status history.
- Automatic student notifications after status changes.
- Feedback collection after resolution.
- Duplicate feedback prevention.

## 3. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Application development |
| Streamlit | Web user interface |
| SQLite | Database |
| NLTK | Natural Language Processing |
| Naive Bayes | AI classification |
| Regular Expressions | Text tokenization |
| Pickle | Model storage |
| Pandas | Data processing |
| Plotly | Interactive charts |
| OpenPyXL | Excel reports |
| ReportLab | PDF reports |
| Pytest | Automated testing |

## 4. AI Model Details

The application uses an NLTK Naive Bayes classifier.

### Training Dataset

The current training dataset contains 60 labeled complaint examples across five categories.

| Category | Training examples |
|---|---:|
| Wi-Fi | 10 |
| Electrical | 15 |
| Laboratory | 15 |
| Water | 10 |
| Cleanliness | 10 |
| **Total** | **60** |

### Classification Process

1. Receive the complaint description.
2. Convert text into lowercase.
3. Extract words using regular expressions.
4. Generate Boolean word-presence features.
5. Pass extracted features to the trained Naive Bayes classifier.
6. Predict the most likely complaint category.
7. Calculate the predicted probability as a confidence percentage.
8. Flag uncertain predictions for administrator review.

The trained model is stored in:

`models/complaint_model.pkl`

**Note:** The displayed confidence is the model's estimated probability, not a guarantee of prediction accuracy. A larger and more diverse dataset and independent evaluation are recommended for future improvement.

## 5. Project Structure

Smart_Campus_Complaint/
│
├── app.py
├── database.py
├── classifier.py
├── train_model.py
├── requirements.txt
├── README.md
├── .gitignore
│
├── models/
│   └── complaint_model.pkl
│
├── test_database.py
└── test_security.py

Do not commit `secrets.toml`, private database files, student profile photographs, or credentials to a public repository.

## 6. Installation and Setup

### Prerequisites
- Python 3.13 or a compatible Python version.
- pip package manager.
- Windows, Linux, or macOS.

### Step 1: Open the project directory

```bash
cd Smart_Campus_Complaint
```

### Step 2: Create a virtual environment

```bash
python -m venv .venv
```

### Step 3: Activate the environment

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### Step 4: Install dependencies

```bash
pip install -r requirements.txt
```

### Step 5: Train the AI model if needed

```bash
python train_model.py
```

### Step 6: Start the application

```bash
python -m streamlit run app.py
```

The application will open in your default browser.

## 7. Automated Testing

Run the test suite:

```bash
python -m pytest -v
```

Latest recorded test result:

- Database workflow: Passed.
- Database initialization preserves existing records: Passed.
- Database connection cleanup after errors: Passed.
- Student registration and duplicate registration: Passed.
- Correct and incorrect password authentication: Passed.
- Inactive account rejection: Passed.
- Password hashing and security checks: Passed.

**Latest result: 10 tests passed.**

Additional manual verification included complaint submission, AI prediction, administrator status updates, student notifications, complaint history, feedback, and database backup integrity.

## 8. Database Management

The application uses SQLite to store student accounts, complaints, notifications, status history, and feedback.

Main database:

`database/smart_campus.db`

A backup copy is maintained separately to help protect application data.

## 9. Project Objectives

- Simplify campus complaint registration.
- Reduce manual complaint categorization.
- Use AI to classify campus issues.
- Improve communication between students and administrators.
- Provide transparent complaint status tracking.
- Improve administrative monitoring through analytics.
- Collect student feedback after complaint resolution.

## 10. Future Enhancements

- Expand the AI training dataset.
- Perform independent model accuracy evaluation.
- Add email and SMS notifications.
- Support multilingual complaint descriptions.
- Add advanced role-based administrator management.
- Introduce cloud deployment.
- Add more advanced complaint analytics.

## 11. Author

**Subhash Chandra Bose R**

Bachelor of Engineering
Computer Science and Engineering (AI & ML)

## 12. License

Developed for academic and educational purposes.
