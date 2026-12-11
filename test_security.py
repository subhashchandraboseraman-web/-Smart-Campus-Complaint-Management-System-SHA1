
import pytest
import database


@pytest.fixture
def test_db(tmp_path, monkeypatch):
    """Create a separate temporary database for each test."""
    db_path = tmp_path / "test_security.db"
    monkeypatch.setattr(database, "DATABASE_PATH", db_path)
    database.initialize_database()
    return db_path


def test_student_registration(test_db):
    result = database.register_student(
        "Test Student",
        "TEST2026001",
        "CSE",
        "StrongPass@123"
    )
    assert result is True


def test_duplicate_registration(test_db):
    database.register_student(
        "Test Student",
        "TEST2026002",
        "CSE",
        "StrongPass@123"
    )

    result = database.register_student(
        "Another Student",
        "TEST2026002",
        "AI&ML",
        "AnotherPass@123"
    )

    assert result is False


def test_correct_password_authentication(test_db):
    database.register_student(
        "Test Student",
        "TEST2026003",
        "CSE",
        "StrongPass@123"
    )

    user = database.authenticate_user(
        "TEST2026003",
        "StrongPass@123"
    )

    assert user is not None
    assert user["register_number"] == "TEST2026003"


def test_wrong_password_rejected(test_db):
    database.register_student(
        "Test Student",
        "TEST2026004",
        "CSE",
        "StrongPass@123"
    )

    user = database.authenticate_user(
        "TEST2026004",
        "WrongPass@123"
    )

    assert user is None


def test_inactive_account_rejected(test_db):
    database.register_student(
        "Test Student",
        "TEST2026005",
        "CSE",
        "StrongPass@123"
    )

    connection = database.get_connection()

    try:
        connection.execute(
            "UPDATE users SET is_active = 0 WHERE register_number = ?",
            ("TEST2026005",)
        )
        connection.commit()
    finally:
        connection.close()

    user = database.authenticate_user(
        "TEST2026005",
        "StrongPass@123"
    )

    assert user is None


def test_students_receive_unique_password_salts(test_db):
    database.register_student(
        "Student One",
        "TEST2026010",
        "CSE",
        "StrongPass@123"
    )

    database.register_student(
        "Student Two",
        "TEST2026011",
        "CSE",
        "StrongPass@123"
    )

    connection = database.get_connection()

    try:
        rows = connection.execute("""
            SELECT password_salt
            FROM users
            WHERE register_number IN (?, ?)
            ORDER BY register_number
        """, ("TEST2026010", "TEST2026011")).fetchall()

        assert len(rows) == 2
        assert rows[0]["password_salt"] != rows[1]["password_salt"]

    finally:
        connection.close()


def test_authenticated_user_does_not_expose_password_data(test_db):
    database.register_student(
        "Security Test Student",
        "TEST2026012",
        "CSE",
        "StrongPass@123"
    )

    user = database.authenticate_user(
        "TEST2026012",
        "StrongPass@123"
    )

    assert user is not None
    assert "password_hash" not in user
    assert "password_salt" not in user
