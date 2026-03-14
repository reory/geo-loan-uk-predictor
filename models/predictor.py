import pandas as pd
import numpy as np
from scipy import stats
from database.queries import get_loans_dataframe

# SciPy reads numeric input only.

"""🧮 How the Geo-Loan Engine Works
The risk engine uses a Three-Step Statistical Pipeline:

HOW THE MATH WORKS:
1. LEVEL THE FIELD: Credit scores (700) and Debt ratios (0.3) are different sizes. 
We use Z-Scores to turn them into 'distance from average' so we can compare them fairly.
2. THE SCORE: Risk = (High Debt) - (Good Credit) - (Work Experience).
3. THE SQUASH: The result could be any number. We use a 'Sigmoid' function to 
squish that number into a simple 0 to 1 scale (0% to 100% risk).
4. THE GRADE: Scores are labeled: 'Safe', 'Caution', or 'High Risk'.
"""

def calculate_loan_risks():
    """Advanced risk analysis using SciPy for stats normalization"""
    
    df = get_loans_dataframe()
    
    # Fill any missing values with 0 so SciPy does not crash
    df = df.fillna(0)
    
    if df is None or df.empty:
        print("No data found to analyze!")
        return None

    # Use SciPy to calculate  Z scores for credit score
    # Measure how many standard deviations they are from the "norm"
    # We use z score to see how many bad a credit score is relative to the norm
    df['credit_z'] = stats.zscore(df['credit_score'])

    # Use SciPy to calculate z scores for dti (Debt To Income)
    df['dti_z'] = stats.zscore(df['debt_to_income'].astype(float))

    # Calculate Z-score for employment stability (more years = lower risk)
    df['emp_z'] = stats.zscore(df['years_employed'])

    # Combine the stats scores
    # A negative z score is bad credit, a positive score in DTI is bad
    combined_stats = (df['dti_z'] - df['credit_z'] - df['emp_z']) 

    # Use a logistic sigmoid style function to squash the risk between 0 and 1
    df['risk_score'] = 1 / (1 + np.exp(-combined_stats))

    # Final adjustments and grading
    df.loc[df['is_defaulted'] == 1, 'risk_score'] += 0.2
    df['risk_score'] = df['risk_score'].clip(0, 1)
    
    # Group numeric risk scores into meaningful human readable business categories
    # 'Safe', 'Caution', 'High Risk'
    df['risk_grade'] = pd.cut(
        df['risk_score'], 
        bins=[-0.1, 0.4, 0.7, 1.1], # Ranges (slightly wider to catch 0 and 1)
        labels=['Safe', 'Caution', 'High Risk']
    )
    
    return df

