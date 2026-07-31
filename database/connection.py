import os

import mysql.connector
from dotenv import load_dotenv
from mysql.connector import Error

load_dotenv()

def get_connection():
    """Manages the handshake between Python and the MySQL server."""
    
    try:
        # Establish database connection using secure environment
        conn =  mysql.connector.connect(
            host=os.getenv("DB_HOST"),
            user=os.getenv("DB_USER"),
            password=os.getenv("DB_PASSWORD"),
            database=os.getenv("DB_NAME")
        )
        
        # Verify the connection was successful
        if conn.is_connected():
            #print("Successfully connected to geoloan_db!")
            return conn
        
    except Error as e:
        # Report common issues like mistyped passwords or server being down
        print(f"Connection failed: {e}")
        return None