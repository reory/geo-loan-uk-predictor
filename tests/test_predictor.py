import pytest
import pandas as pd
from models.predictor import calculate_loan_risks

def test_risk_grade_calculations(sample_loan_data, mocker):
    """Check if numeric scores are mapped to the correct text grade inputs."""

    # Mock the db call
    mocker.patch(
        'models.predictor.get_loans_dataframe', return_value=sample_loan_data)

    # Run the SciPy calculation
    df_result = calculate_loan_risks()

    # 1. Check Mandy (Should be Safe)
    mandy_grade = df_result.loc[df_result[
        'borrower_name'] == 'Mandy', 'risk_grade'].values[0]
    assert mandy_grade == 'Safe'

    # 2. Check Charlie (Should be High Risk)
    charlie_grade = df_result.loc[df_result[
        'borrower_name'] == 'Charlie', 'risk_grade'].values[0]
    assert charlie_grade == 'High Risk'
    
def test_zscore_math_integrity(sample_loan_data, mocker):
    """Ensure the risk_score column is actually created and within 0-1 range."""

    mocker.patch('models.predictor.get_loans_dataframe', 
                 return_value=sample_loan_data
    )

    df_result = calculate_loan_risks()

    # Check that scores were normalized correctly
    assert 'risk_score' in df_result.columns
    assert df_result['risk_score'].max() <= 1.0
    assert df_result['risk_score'].min() >= 0.0