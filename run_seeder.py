import sqlite3

from database.queries import seed_database

# 1. Make sure the function is working.
print("Connecting to MySQL and generating 500 fake UK borrowers...")

try:
    # 2. Call the function in queries.py
    seed_database(num_records=500)
    print("🚀 Success! Your database is now populated.")
except  (sqlite3.Error, OSError, ValueError)as e:
    print(f"❌ Something went wrong: {e}")

#notes----------------------------------------------
# To "clear the tables" before you seed, 
# run this SQL command in your MySQL terminal:
# TRUNCATE TABLE loans;