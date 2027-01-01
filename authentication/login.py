import psycopg2
import hashlib
from datetime import datetime

try:
    from database.config import DATABASE_NAME, IP_ADDRESS, PORT, USER_NAME, DATABASE_PASSWORD
except ImportError:
    from config import DATABASE_NAME, IP_ADDRESS, PORT, USER_NAME, DATABASE_PASSWORD


# AUTHENTICATE USER AND RETURN THE ACCOUNT ROW
def authenticate_user(username, password):
    if username == "" or password == "":
        return None  # INVALID CREDENTIALS
    if len(password) < 8 or len(username) < 3 or len(username) > 50:
        return None  # INVALID INPUT LENGTH
    # HASH THE PASSWORD USING SHA-256
    hashed_password = hashlib.sha256(password.encode()).hexdigest()

    try:
        conn = psycopg2.connect(
            host=IP_ADDRESS,
            database=DATABASE_NAME,
            user=USER_NAME,
            password=DATABASE_PASSWORD,
        )
        cursor = conn.cursor()
        query = (
            "SELECT * FROM user_account "
            "WHERE username = %s AND password_hash = %s AND is_active = TRUE"
        )
        cursor.execute(query, (username, hashed_password))
        user = cursor.fetchone()
        cursor.close()
        conn.close()
        return user
    except Exception as e:
        print("Error connecting to the database:", e)
        return None


# LOGIN TO USER
def login_user(username, password):
    return authenticate_user(username, password) is not None


# REGISTER ACCOUNT
def register_new_sheikh(person_data, sheikh_data, user_data):
    today = datetime.now().date().isoformat()
    # CHECK PERSON DATA
    if (
        person_data['first_name'] == ""
        or person_data['last_name'] == ""
        or person_data['phone'] == ""
        or person_data['birth_date'] == ""
        or person_data['birth_date'] < "1900-01-01"
        or person_data['birth_date'] > today
    ):
        return False  # INVALID CREDENTIALS
    # CHECK USER DATA
    if (
        len(user_data['password']) < 8
        or len(user_data['username']) < 3
        or len(user_data['username']) > 50
        or user_data['username'] == ""
        or user_data['password'] == ""
    ):
        return False  # INVALID USER DATA
    # CHECK SHEIKH DATA
    teaches_quran = sheikh_data.get('teaches_quran')
    teaches_fiqh = sheikh_data.get('teaches_fiqh')
    if (
        sheikh_data['start_date'] == ""
        or sheikh_data['start_date'] < person_data['birth_date']
        or sheikh_data['start_date'] > today
        or sheikh_data['start_date'].split('-')[0] < person_data['birth_date'].split('-')[0]
        or str(teaches_quran) not in ['True', 'False', 'true', 'false']
        or str(teaches_fiqh) not in ['True', 'False', 'true', 'false']
    ):
        return False  # INVALID SHEIKH DATA
    teaches_quran = teaches_quran is True or str(teaches_quran).lower() == 'true'
    teaches_fiqh = teaches_fiqh is True or str(teaches_fiqh).lower() == 'true'
    if not teaches_quran and not teaches_fiqh:
        return False  # MUST TEACH AT LEAST ONE SUBJECT

    # HASH THE PASSWORD USING SHA-256
    hashed_password = hashlib.sha256(user_data['password'].encode()).hexdigest()
    conn = None
    try:
        conn = psycopg2.connect(
            host=IP_ADDRESS,
            database=DATABASE_NAME,
            user=USER_NAME,
            password=DATABASE_PASSWORD,
        )
        cursor = conn.cursor()

        # INSERT PERSON DATA
        person_query = "INSERT INTO person (first_name, last_name, birth_date, phone) VALUES (%s, %s, %s, %s) RETURNING person_id"
        cursor.execute(person_query, (person_data['first_name'], person_data['last_name'], person_data['birth_date'], person_data['phone']))
        person_id = cursor.fetchone()[0]

        # INSERT SHEIKH DATA
        sheikh_query = "INSERT INTO sheikh (person_id, start_date, teaches_quran, teaches_fiqh) VALUES (%s, %s, %s, %s)"
        cursor.execute(sheikh_query, (person_id, sheikh_data['start_date'], teaches_quran, teaches_fiqh))

        # INSERT USER ACCOUNT DATA
        user_query = "INSERT INTO user_account (person_id, username, password_hash, role) VALUES (%s, %s, %s, 'SHEIKH')"
        cursor.execute(user_query, (person_id, user_data['username'], hashed_password))

        conn.commit()
        cursor.close()
        return True  # REGISTRATION SUCCESSFUL
    except Exception as e:
        if conn:
            conn.rollback()
        print("Error connecting to the database:", e)
        return False  # REGISTRATION FAILED
    finally:
        if conn:
            conn.close()
