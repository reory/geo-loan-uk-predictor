import pandas as pd
from mysql.connector import Error

from database.connection import get_connection
from database.queries import (
    add_single_borrower,
    delete_loan_from_db,
    get_loans_dataframe,
    seed_database,
)


def test_get_connection_handles_database_error(mocker):
    """Verify that connection failures return None."""

    mocker.patch(
        "database.connection.mysql.connector.connect",
        side_effect=Error("Connection failed"),
    )

    result = get_connection()

    assert result is None


def test_get_connection_success(mocker):
    """Verify that a successful MySQL connection is returned."""

    mock_conn = mocker.Mock()
    mock_conn.is_connected.return_value = True

    mock_connect = mocker.patch(
        "database.connection.mysql.connector.connect",
        return_value=mock_conn,
    )

    result = get_connection()

    mock_connect.assert_called_once()

    assert result is mock_conn


def test_delete_loan_success(mocker):
    """Verify that delete function triggers the correct MySQL command."""

    # Mock the db connection and cursor
    mock_conn = mocker.patch("database.queries.get_connection")
    mock_cursor = mock_conn.return_value.cursor.return_value

    # Run the function
    result = delete_loan_from_db(101)

    # Check if execute was called with the right ID
    mock_cursor.execute.assert_called_with(
        "DELETE FROM loans WHERE id = %s", (101,)
    )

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


def test_get_loans_dataframe_returns_dataframe(mocker):
    """Verify that loan data is loaded from MySQL into a DataFrame."""

    mock_conn = mocker.Mock()

    expected_df = pd.DataFrame(
        [{"id": 1, "borrower_name": "Roy"}]
    )

    mocker.patch(
        "database.queries.get_connection",
        return_value=mock_conn,
    )

    mock_read_sql = mocker.patch(
        "pandas.read_sql",
        return_value=expected_df,
    )

    result = get_loans_dataframe()

    mock_read_sql.assert_called_once_with(
        "SELECT * FROM loans",
        mock_conn,
    )

    assert result.equals(expected_df)

    mock_conn.close.assert_called_once()


def test_get_loans_dataframe_handles_connection_failure(mocker):
    """Verify that an empty DataFrame is returned when the database is unavailable."""

    mocker.patch(
        "database.queries.get_connection",
        return_value=None,
    )

    result = get_loans_dataframe()

    assert isinstance(result, pd.DataFrame)
    assert result.empty


def test_seed_database_populates_database(mocker):
    """Verify that synthetic borrower records are inserted and committed."""

    mock_conn = mocker.Mock()
    mock_cursor = mock_conn.cursor.return_value

    mocker.patch(
        "database.queries.get_connection",
        return_value=mock_conn,
    )

    seed_database(num_records=1)

    assert mock_cursor.execute.called

    mock_conn.commit.assert_called_once()
    mock_conn.close.assert_called_once()


def test_seed_database_handles_missing_connection(mocker):
    """Verify that seeding exits cleanly when no database connection exists."""

    mocker.patch(
        "database.queries.get_connection",
        return_value=None,
    )

    seed_database(num_records=1)
