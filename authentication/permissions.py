import psycopg2
from database.config import DATABASE_NAME, IP_ADDRESS, PORT, USER_NAME, DATABASE_PASSWORD

# ADMIN PRIVILEGES
def is_admin(user):
    return user.role == 'admin'

def check_if_admin(user_id):
    try:
        conn = psycopg2.connect(
            host=IP_ADDRESS,
            database=DATABASE_NAME,
            user=USER_NAME,
            password=DATABASE_PASSWORD
        )
        cursor = conn.cursor()
        query = "SELECT role FROM user_account WHERE id = %s"
        cursor.execute(query, (user_id,))
        result = cursor.fetchone()
        cursor.close()
        conn.close()

        if result and result[0] == 'admin':
            return True
        else:
            return False

    except Exception as e:
        print("Error connecting to the database:", e)
        return False

