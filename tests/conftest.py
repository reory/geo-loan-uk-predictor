import pandas as pd
import pytest


@pytest.fixture
def sample_loan_data():
    """Provides a consistent DataFrame for testing analysis logic."""

    data = {
        'id': [1, 2, 3],
        'borrower_name': ['Mandy', 'Billy', 'Charlie'],
        'amount': [10_000, 50_000, 5_000],
        'credit_score': [750, 600, 450],
        'debt_to_income': [0.2, 0.4, 0.8],
        'years_employed': [10, 5, 1],
        'risk_score': [0.2, 0.5, 0.9],
        'is_defaulted': [0, 0, 0]
    }
    return pd.DataFrame(data)

@pytest.fixture
def mock_db(mocker):
    """Prevents tests from actually hitting the live MySQL server."""

    return mocker.patch('mysql.connector.connect')