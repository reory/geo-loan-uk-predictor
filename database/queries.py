import random
import sqlite3

import mysql.connector
import pandas as pd
from faker import Faker

from database.connection import get_connection
from database.uk_regions_data import UK_CITY_OUTCODES

# Initialize Faker for UK-specific 
fake = Faker('en_GB')


def seed_database(num_records=500):
    """Fill the MySQL table with synthetic UK borrower data."""

    conn = get_connection()
    if not conn: 
        return
    cursor = conn.cursor()

    # This uses the outcodes from the imported list.
    uk_outcodes = UK_CITY_OUTCODES 

    # Add these regions to the uk_regions table first
    for code in uk_outcodes:
        # Realistic UK averages for 2026 £20k - 75k
        avg_income = random.uniform(20_000, 75_000)
        # Realistic UK averages for 2026 - 60% - 82%
        emp_rate = random.uniform(0.60, 0.82)

        cursor.execute(
            "INSERT IGNORE INTO uk_regions (outcode, avg_income, employment_rate)"
            "VALUES (%s, %s, %s)",
            (code, avg_income, emp_rate)
        )

    # Create fake borrowers with mixed risk profiles
    for _ in range(num_records):
        name = fake.name()
        # Realistic ranges from £500 emergency loans to £1M business loans
        amount = round(random.uniform(500, 1_000_000), 2)
        outcode = random.choice(uk_outcodes).strip()
        # Added financial logic
        credit_score = random.randint(300, 850)
        years_employed = random.randint(0, 40)
        # Debt to Income ratio
        dti = round(random.uniform(0.1, 0.95), 2)
        
        # 15% chance of being a defaulted loan for the SciPy model to study
        is_defaulted = 1 if random.random() < 0.15 else 0
        
        # Triple quotes better for MySQL usage.
        query = """
            INSERT INTO loans (
                borrower_name, amount, outcode, is_defaulted,
                credit_score, years_employed, debt_to_income
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """

        cursor.execute(query, (
            name, amount, outcode, is_defaulted,
            credit_score, years_employed, dti
        ))
    
    # Push all changes to the database
    conn.commit()
    cursor.close()
    conn.close()
    print(f"Success! {num_records} UK borrowers added to MySQL.")


def get_loans_dataframe():
    """Pulls all infom from MySQL into a pandas dataframe for the UI/Map"""

    conn = get_connection()

    if conn is None:
        print("Error could not retrieve data because the connection failed")
        # Returns an empty table so the app does not crash
        return pd.DataFrame()
    
    try: 
        query = "SELECT * FROM loans"
        # Move database data into python analysis
        df = pd.read_sql(query, conn)
        return df
    finally:
           # Ensures app is closed even if the data earlier on fails.
           conn.close()


def add_single_borrower(name, amount, outcode, credit_score, years_employed, dti):
    """Inserts a specific borrower entered from the UI into MySQL"""

    conn = get_connection()
    if not conn: 
        return False

    try:
        cursor = conn.cursor()

        # Generate realistic/random data for new outcodes
        # £20,000 - £75,000
        rand_income = random.uniform(20_000, 75_000)
        # Generate a decimal between 0.60 and 0.82 for the local employment rate
        # These figures come from the ONS UK. 60% lowest, 82% highest
        rand_employment = random.uniform(0.60, 0.82)

        # Ensure the outcode exists in the uk_regions first
        cursor.execute(
            "INSERT IGNORE INTO uk_regions (outcode, avg_income, employment_rate)"
            "VALUES (%s, %s, %s)",
            (outcode, rand_income, rand_employment)
        )

        query = """
            INSERT INTO loans (
                borrower_name, amount, outcode, credit_score,
                years_employed, debt_to_income, is_defaulted
            )
            VALUES (%s, %s, %s, %s, %s, %s, 0)
        """
        cursor.execute(query, (name, amount, outcode, credit_score,
                               years_employed, dti))
        conn.commit()
        return True
    
    except sqlite3.Error as e:
        print(f"Database Error: {e}")
        return False
    finally:
        conn.close()


def delete_loan_from_db(loan_id):
    """Removes a specific record from MySQL based on its primary key."""
    
    try:
        # Use your existing connection logic here
        conn = get_connection()
        if not conn: 
            return False
        
        cursor = conn.cursor()
        
        # MySQL uses %s as the placeholder instead of ?
        query = "DELETE FROM loans WHERE id = %s"
        cursor.execute(query, (loan_id,))
        
        conn.commit()
        cursor.close()
        conn.close()
        return True
    except mysql.connector.Error as err:
        print(f"MySQL Error: {err}")
        return False


def update_loan_risk_scores(results_df):
    """Saves the risk scores and returns them back to MySQL database."""

    conn = get_connection()
    if not conn: 
        return

    try:
        cursor = conn.cursor()
        for _, row in results_df.iterrows():

            query = """
                UPDATE loans
                SET risk_score = %s, risk_grade = %s
                WHERE id = %s
            """
            cursor.execute(query, (
                float(row['risk_score']),
                row['risk_grade'],
                int(row['id'])
            ))
        conn.commit()
        print(f"Successfully Updated ✅ {len(results_df)} risk scores in db.")
    except sqlite3.Error as e:
        print(f"🔴 Error saving scores: {e}")
    finally:
        conn.close()