from copy import error

import psycopg2

ps = psycopg2
# CONNECT TO THE DATABASE
def get_connection():
    try:
        conn = ps.connect(
            host="localhost",
            port=5432,
            database="postgres",
            user="postgres",
            password="12345678"
        )
        return conn
    except Exception as e:
        print(f"Error connecting to database: {e}")
        print("error type:", type(e).__name__)
        print("error details:", repr(e))
        return None 
