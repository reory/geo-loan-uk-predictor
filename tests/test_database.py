import pytest  # noqa
from database.queries import delete_loan_from_db, add_single_borrower


def test_delete_loan_success(mocker):
    """Verify that delete function triggers the correct MySQL command."""

    # Mock the db connection and cursor
    mock_conn = mocker.patch("database.queries.get_connection")
    mock_cursor = mock_conn.return_value.cursor.return_value

    # Run the function
    result = delete_loan_from_db(101)

    # Check if execute was called with the right ID
    mock_cursor.execute.assert_called_with("DELETE FROM loans WHERE id = %s", (101,))

    # Enusure commit was called to save the change
    mock_conn.return_value.commit.assert_called_once()
    assert result is True


def test_add_borrower_logic(mocker):
    """Verify adding a borrower sends the right data to MySQL."""

    mock_conn = mocker.patch("database.queries.get_connection")
    mock_cursor = mock_conn.return_value.cursor.return_value

    # Simulate adding a borrower
    success = add_single_borrower("Test User", 5_000, "LS1", 700, 5, 0.3)

    assert success is True

    # Verify the SQL execute was called (this ensures logic reaches the DB layer)
    assert mock_cursor.execute.called
