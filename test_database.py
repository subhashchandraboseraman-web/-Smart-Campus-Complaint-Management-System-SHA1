
import database
import pytest


def test_database_workflow(tmp_path, monkeypatch):
    # Use a temporary database so real student records remain untouched.
    test_db = tmp_path / "test_smart_campus.db"
    monkeypatch.setattr(database, "DATABASE_PATH", test_db)

    # Test 1: Initialize database
    database.initialize_database()

    # Test 2: Insert complaint
    complaint_id = database.add_complaint(
        student_name="Test Student",
        department="CSE",
        title="Wi-Fi Not Working",
        description="Internet is not working in the computer lab.",
        category="Wi-Fi",
        priority="High"
    )
    assert complaint_id is not None

    try:
        # Test 3: Retrieve all complaints
        complaints = database.get_all_complaints()
        assert len(complaints) >= 1

        # Test 4: Retrieve complaint by ID
        complaint = database.get_complaint_by_id(complaint_id)
        assert complaint is not None
        assert complaint["student_name"] == "Test Student"

        # Test 5: Update complaint status
        updated = database.update_complaint_status(
            complaint_id, "In Progress"
        )
        assert updated is True

        updated_complaint = database.get_complaint_by_id(complaint_id)
        assert updated_complaint["status"] == "In Progress"

        # Test 6: Complaint statistics
        statistics = database.get_complaint_statistics()
        assert statistics["total"] >= 1

        # Test 7: Category statistics
        categories = database.get_complaints_by_category()
        assert len(categories) >= 1

        # Test 8: Priority statistics
        priorities = database.get_complaints_by_priority()
        assert len(priorities) >= 1

    finally:
        # Test 9: Clean up test records
        connection = database.get_connection()
        try:
            for table in (
                "complaint_feedback",
                "notifications",
                "complaint_status_history"
            ):
                connection.execute(
                    f"DELETE FROM {table} WHERE complaint_id = ?",
                    (complaint_id,)
                )
            connection.commit()
        finally:
            connection.close()

        deleted = database.delete_complaint(complaint_id)
        assert deleted is True
        assert database.get_complaint_by_id(complaint_id) is None



def test_database_initialization_preserves_existing_records(
    tmp_path, monkeypatch
):
    # Use a separate temporary database.
    test_db = tmp_path / "test_preservation.db"
    monkeypatch.setattr(database, "DATABASE_PATH", test_db)

    # First initialization.
    database.initialize_database()

    # Insert a test complaint.
    complaint_id = database.add_complaint(
        student_name="Preservation Test",
        department="CSE",
        title="Database Preservation Test",
        description="Checking whether initialization preserves records.",
        category="Wi-Fi",
        priority="Medium"
    )

    # Initialize again, simulating an application restart.
    database.initialize_database()

    # Verify that the original complaint still exists.
    complaint = database.get_complaint_by_id(complaint_id)

    assert complaint is not None
    assert complaint["student_name"] == "Preservation Test"
    assert complaint["title"] == "Database Preservation Test"



def test_add_complaint_closes_connection_on_error(monkeypatch):
    class FakeCursor:
        def execute(self, *args, **kwargs):
            raise RuntimeError("Simulated database error")

    class FakeConnection:
        closed = False

        def cursor(self):
            return FakeCursor()

        def rollback(self):
            pass

        def close(self):
            self.closed = True

    fake_connection = FakeConnection()

    monkeypatch.setattr(
        database,
        "get_connection",
        lambda: fake_connection
    )

    with pytest.raises(RuntimeError, match="Simulated database error"):
        database.add_complaint(
            student_name="Test Student",
            department="CSE",
            title="Test Complaint",
            description="Testing connection cleanup.",
            category="Wi-Fi",
            priority="Medium"
        )

    assert fake_connection.closed is True
