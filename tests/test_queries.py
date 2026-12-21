import pandas as pd

from database.queries import get_loans_dataframe


def test_get_loans_dataframe_returns_dataframe(mocker):
    """Verify that loan data is read from MySQL and returned as a DataFrame."""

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