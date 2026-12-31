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
    if (
        sheikh_data['gender'] not in ['M', 'F']
        or sheikh_data['start_date'] == ""
        or sheikh_data['start_date'] < person_data['birth_date']
        or sheikh_data['start_date'] > today
        or sheikh_data['start_date'].split('-')[0] < person_data['birth_date'].split('-')[0]
        or sheikh_data['teaches_quran'] not in ['True', 'False']
        or sheikh_data['teaches_fiqh'] not in ['True', 'False']
    ):
        return False  # INVALID SHEIKH DATA

    # HASH THE PASSWORD USING SHA-256
    hashed_password = hashlib.sha256(user_data['password'].encode()).hexdigest()
    try:
        conn = psycopg2.connect(
            host=IP_ADDRESS,
            database=DATABASE_NAME,
            user=USER_NAME,
            password=DATABASE_PASSWORD,
        )
        cursor = conn.cursor()

        # INSERT PERSON DATA
        person_query = "INSERT INTO person (first_name, last_name, phone, birth_date) VALUES (%s, %s, %s, %s) RETURNING id"
        cursor.execute(person_query, (person_data['first_name'], person_data['last_name'], person_data['phone'], person_data['birth_date']))
        person_id = cursor.fetchone()[0]

        # INSERT SHEIKH DATA
        name = f"{person_data['first_name']} {person_data['last_name']}".strip()
        sheikh_query = "INSERT INTO sheikh (name, person_id, gender, start_date, teaches_quran, teaches_fiqh) VALUES (%s, %s, %s, %s, %s, %s) RETURNING id"
        cursor.execute(sheikh_query, (name, person_id, sheikh_data['gender'], sheikh_data['start_date'], sheikh_data['teaches_quran'], sheikh_data['teaches_fiqh']))
        cursor.fetchone()

        # INSERT USER ACCOUNT DATA
        user_query = "INSERT INTO user_account (username, password_hash, person_id, role) VALUES (%s, %s, %s, 'sheikh') RETURNING id"
        cursor.execute(user_query, (user_data['username'], hashed_password, person_id))

        conn.commit()
        cursor.close()
        conn.close()

        return True  # REGISTRATION SUCCESSFUL
    except Exception as e:
        print("Error connecting to the database:", e)
        return False  # REGISTRATION FAILED
