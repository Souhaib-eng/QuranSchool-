import psycopg2
try:
    from database.config import DATABASE_NAME, DATABASE_PASSWORD, IP_ADDRESS, PORT, USER_NAME
except ImportError:
    from config import DATABASE_NAME, DATABASE_PASSWORD, IP_ADDRESS, PORT, USER_NAME
# USER ACCOUNT MANAGEMENT QUERIES
# GET USER BY USERNAME
def get_user_by_username(username):
    if len(username) < 3:
        return None
    try:
        conn = psycopg2.connect(
            host= IP_ADDRESS,
            database= DATABASE_NAME,
            user=USER_NAME,
            password=DATABASE_PASSWORD
        )
        cursor = conn.cursor()
        query = "SELECT * FROM users WHERE username = %s"
        cursor.execute(query, (username,))
        user = cursor.fetchone()
        cursor.close()
        conn.close()
        return user
    except Exception as e:
        print(f"Error fetching user by username: {e}")
        return None
# GET USER BY ID
def get_user_by_id(user_id):
    try:
        conn = psycopg2.connect(
            host=IP_ADDRESS,
            database=DATABASE_NAME,
            user=USER_NAME,
            password=DATABASE_PASSWORD
        )
        cursor = conn.cursor()
        query = "SELECT * FROM users WHERE id = %s"
        cursor.execute(query, (user_id,))
        user = cursor.fetchone()
        cursor.close()
        conn.close()
        return user
    except Exception as e:
        print(f"Error fetching user by ID: {e}")
        return None

# GET PERSON BY ID
def get_person_by_id(person_id):
    try:
        conn = psycopg2.connect(
            host=IP_ADDRESS,
            database=DATABASE_NAME,
            user=USER_NAME,
            password=DATABASE_PASSWORD
        )
        cursor = conn.cursor()
        query = "SELECT id, first_name, last_name, birth_date, phone FROM person WHERE id = %s"
        cursor.execute(query, (person_id,))
        person = cursor.fetchone()
        cursor.close()
        conn.close()
        return person
    except Exception as e:
        print(f"Error fetching person by ID: {e}")
        return None

# UPDATE PERSON PROFILE
def update_person(person_id, person_data):
    try:
        conn = psycopg2.connect(
            host=IP_ADDRESS,
            database=DATABASE_NAME,
            user=USER_NAME,
            password=DATABASE_PASSWORD
        )
        cursor = conn.cursor()
        query = (
            "UPDATE person SET first_name = %s, last_name = %s, birth_date = %s, phone = %s "
            "WHERE id = %s RETURNING id, first_name, last_name, birth_date, phone"
        )
        cursor.execute(query, (
            person_data['first_name'],
            person_data['last_name'],
            person_data['birth_date'],
            person_data['phone'],
            person_id,
        ))
        person = cursor.fetchone()
        conn.commit()
        cursor.close()
        conn.close()
        return person
    except Exception as e:
        print(f"Error updating person: {e}")
        return None

# CREATE USER ACCOUNT 
def create_user_account(username, password_hash, person_id, role):
    try:
        conn = psycopg2.connect(
            host=IP_ADDRESS,
            database=DATABASE_NAME,
            user=USER_NAME,
            password=DATABASE_PASSWORD
        )
        cursor = conn.cursor()
        query = "INSERT INTO user_account (username, password_hash, person_id, role) VALUES (%s, %s, %s, %s) RETURNING *"
        cursor.execute(query, (username, password_hash, person_id, role))
        user = cursor.fetchone()
        conn.commit()
        cursor.close()
        conn.close()
        return user
    except Exception as e:
        print(f"Error creating user account: {e}")
        return None

# UPDATE USER ACCOUNT USERNAME
def update_user_account_username(user_id, new_username):
    try:
        conn = psycopg2.connect(
            host=IP_ADDRESS,
            database=DATABASE_NAME,
            user=USER_NAME,
            password=DATABASE_PASSWORD
        )
        cursor = conn.cursor()
        query = "UPDATE user_account SET username = %s WHERE id = %s RETURNING *"
        cursor.execute(query, (new_username, user_id))
        updated_user = cursor.fetchone()
        conn.commit()
        cursor.close()
        conn.close()
        return updated_user
    except Exception as e:
        print(f"Error updating user account username: {e}")
        return None

# UPDATE USER ACCOUNT PASSWORD
def update_user_account_password(user_id, new_password_hash):
    try:
        conn = psycopg2.connect(
            host=IP_ADDRESS,
            database=DATABASE_NAME,
            user=USER_NAME,
            password=DATABASE_PASSWORD
        )
        cursor = conn.cursor()
        query = "UPDATE user_account SET password_hash = %s WHERE id = %s RETURNING *"
        cursor.execute(query, (new_password_hash, user_id))
        updated_user = cursor.fetchone()
        conn.commit()
        cursor.close()
        conn.close()
        return updated_user
    except Exception as e:
        print(f"Error updating user account password: {e}")
        return None

# DEACTIVATE USER ACCOUNT -ADMIN ONLY-
def deactivate_user_account(user_id):
    try:
        conn = psycopg2.connect(
            host=IP_ADDRESS,
            database=DATABASE_NAME,
            user=USER_NAME,
            password=DATABASE_PASSWORD
        )
        cursor = conn.cursor()
        query = "UPDATE user_account SET is_active = FALSE WHERE id = %s RETURNING *"
        cursor.execute(query, (user_id,))
        updated_user = cursor.fetchone()
        conn.commit()
        cursor.close()
        conn.close()
        return updated_user
    except Exception as e:
        print(f"Error deactivating user account: {e}")
        return None

# GET ALL USERS -ADMIN ONLY-
def get_all_users():
    try:
        conn = psycopg2.connect(
            host=IP_ADDRESS,
            database=DATABASE_NAME,
            user=USER_NAME,
            password=DATABASE_PASSWORD
        )
        cursor = conn.cursor()
        query = "SELECT * FROM user_account"
        cursor.execute(query)
        users = cursor.fetchall()
        cursor.close()
        conn.close()
        return users
    except Exception as e:
        print(f"Error fetching all users: {e}")
        return None

# STUDENT MANAGEMENT QUERIES
# GET ALL STUDENTS
def get_all_students():
    try:
        conn = psycopg2.connect(
            host=IP_ADDRESS,
            database=DATABASE_NAME,
            user=USER_NAME,
            password=DATABASE_PASSWORD
        )
        cursor = conn.cursor()
        query = "SELECT * FROM student"
        cursor.execute(query)
        students = cursor.fetchall()
        cursor.close()
        conn.close()
        return students
    except Exception as e:
        print(f"Error fetching all students: {e}")
        return None

# GET STUDENT BY ID
def get_student_by_id(student_id):
    try:
        conn = psycopg2.connect(
            host=IP_ADDRESS,
            database=DATABASE_NAME,
            user=USER_NAME,
            password=DATABASE_PASSWORD
        )
        cursor = conn.cursor()
        query = "SELECT * FROM student WHERE id = %s"
        cursor.execute(query, (student_id,))
        student = cursor.fetchone()
        cursor.close()
        conn.close()
        return student
    except Exception as e:
        print(f"Error fetching student by ID: {e}")
        return None

# SEARCH STUDENTS BY NAME
def search_students_by_name(text_input):
    try:
        conn = psycopg2.connect(
            host=IP_ADDRESS,
            database=DATABASE_NAME,
            user=USER_NAME,
            password=DATABASE_PASSWORD
        )
        cursor = conn.cursor()
        query = "SELECT * FROM student WHERE name ILIKE %s"
        cursor.execute(query, (f"%{text_input}%",))
        students = cursor.fetchall()
        cursor.close()
        conn.close()
        return students
    except Exception as e:
        print(f"Error searching students by name: {e}")
        return None

# ADD STUDENT
def add_student(person_data, student_data):
    try:
        conn = psycopg2.connect(
            host=IP_ADDRESS,
            database=DATABASE_NAME,
            user=USER_NAME,
            password=DATABASE_PASSWORD
        )
        cursor = conn.cursor()
        # Insert into person table
        person_query = "INSERT INTO person (first_name, last_name, birth_date, phone) VALUES (%s, %s, %s, %s) RETURNING id"
        cursor.execute(person_query, (person_data['first_name'], person_data['last_name'], person_data['birth_date'], person_data['phone']))
        person_id = cursor.fetchone()[0]
        
        # Insert into student table
        student_name = student_data.get('name') or f"{person_data.get('first_name', '')} {person_data.get('last_name', '')}".strip()
        student_query = "INSERT INTO student (name, gender, registration_date, memorized_hizb, person_id) VALUES (%s, %s, %s, %s, %s) RETURNING *"
        cursor.execute(student_query, (student_name, student_data['gender'], student_data['registration_date'], student_data['memorized_hizb'], person_id))
        student = cursor.fetchone()
        
        conn.commit()
        cursor.close()
        conn.close()
        return student
    except Exception as e:
        print(f"Error adding student: {e}")
        return None

# UPDATE STUDENT
def update_student(student_id,data):
    try:
        conn = psycopg2.connect(
            host=IP_ADDRESS,
            database=DATABASE_NAME,
            user=USER_NAME,
            password=DATABASE_PASSWORD
        )
        cursor = conn.cursor()
        # Update student table
        student_query = "UPDATE student SET name = COALESCE(%s, name), gender = %s, registration_date = %s, memorized_hizb = %s WHERE id = %s RETURNING *"
        cursor.execute(student_query, (data.get('name'), data['gender'], data['registration_date'], data['memorized_hizb'], student_id))
        updated_student = cursor.fetchone()
        
        conn.commit()
        cursor.close()
        conn.close()
        return updated_student
    except Exception as e:
        print(f"Error updating student: {e}")
        return None

# DELETE STUDENT
def delete_student(student_id):
    try:
        conn = psycopg2.connect(
            host=IP_ADDRESS,
            database=DATABASE_NAME,
            user=USER_NAME,
            password=DATABASE_PASSWORD
        )
        cursor = conn.cursor()
        query = "DELETE FROM student WHERE id = %s RETURNING *"
        cursor.execute(query, (student_id,))
        deleted_student = cursor.fetchone()
        conn.commit()
        cursor.close()
        conn.close()
        return deleted_student
    except Exception as e:
        print(f"Error deleting student: {e}")
        return None

# GET STUDENTS NUMBER
def get_students_number():
    try:
        conn = psycopg2.connect(
            host=IP_ADDRESS,
            database=DATABASE_NAME,
            user=USER_NAME,
            password=DATABASE_PASSWORD
        )
        cursor = conn.cursor()
        query = "SELECT COUNT(*) FROM student"
        cursor.execute(query)
        count = cursor.fetchone()[0]
        cursor.close()
        conn.close()
        return count
    except Exception as e:
        print(f"Error fetching students number: {e}")
        return None

# SHEIKHS MANAGEMENT QUERIES
# GET ALL SHEIKHS
def get_all_sheikhs():
    try:
        conn = psycopg2.connect(
            host=IP_ADDRESS,
            database=DATABASE_NAME,
            user=USER_NAME,
            password=DATABASE_PASSWORD
        )
        cursor = conn.cursor()
        query = "SELECT * FROM sheikh"
        cursor.execute(query)
        sheikhs = cursor.fetchall()
        cursor.close()
        conn.close()
        return sheikhs
    except Exception as e:
        print(f"Error fetching all sheikhs: {e}")
        return None

# GET SHEIKH BY ID
def get_sheikh_by_id(sheikh_id):
    try:
        conn = psycopg2.connect(
            host=IP_ADDRESS,
            database=DATABASE_NAME,
            user=USER_NAME,
            password=DATABASE_PASSWORD
        )
        cursor = conn.cursor()
        query = "SELECT * FROM sheikh WHERE id = %s"
        cursor.execute(query, (sheikh_id,))
        sheikh = cursor.fetchone()
        cursor.close()
        conn.close()
        return sheikh
    except Exception as e:
        print(f"Error fetching sheikh by ID: {e}")
        return None

# SEARCH SHEIKHS BY NAME
def search_sheikhs_by_name(text_input):
    try:
        conn = psycopg2.connect(
            host=IP_ADDRESS,
            database=DATABASE_NAME,
            user=USER_NAME,
            password=DATABASE_PASSWORD
        )
        cursor = conn.cursor()
        query = "SELECT * FROM sheikh WHERE name ILIKE %s"
        cursor.execute(query, (f"%{text_input}%",))
        sheikhs = cursor.fetchall()
        cursor.close()
        conn.close()
        return sheikhs
    except Exception as e:
        print(f"Error searching sheikhs by name: {e}")
        return None

# ADD SHEIKH
def add_sheikh(person_data, sheikh_data):
    try:
        conn = psycopg2.connect(
            host=IP_ADDRESS,
            database=DATABASE_NAME,
            user=USER_NAME,
            password=DATABASE_PASSWORD
        )
        cursor = conn.cursor()
        # Insert into person table
        person_query = "INSERT INTO person (first_name, last_name, birth_date, phone) VALUES (%s, %s, %s, %s) RETURNING id"
        cursor.execute(person_query, (person_data['first_name'], person_data['last_name'], person_data['birth_date'], person_data['phone']))
        person_id = cursor.fetchone()[0]
        
        # Insert into sheikh table
        sheikh_name = sheikh_data.get('name') or f"{person_data.get('first_name', '')} {person_data.get('last_name', '')}".strip()
        sheikh_query = "INSERT INTO sheikh (name, gender, start_date, teaches_quran, teaches_fiqh, person_id) VALUES (%s, %s, %s, %s, %s, %s) RETURNING *"
        cursor.execute(sheikh_query, (sheikh_name, sheikh_data['gender'], sheikh_data['start_date'], sheikh_data['teaches_quran'], sheikh_data['teaches_fiqh'], person_id))
        sheikh = cursor.fetchone()
        
        conn.commit()
        cursor.close()
        conn.close()
        return sheikh
    except Exception as e:
        print(f"Error adding sheikh: {e}")
        return None

# UPDATE SHEIKH
def update_sheikh(sheikh_id,data):
    try:
        conn = psycopg2.connect(
            host=IP_ADDRESS,
            database=DATABASE_NAME,
            user=USER_NAME,
            password=DATABASE_PASSWORD
        )
        cursor = conn.cursor()
        # Update sheikh table
        sheikh_query = "UPDATE sheikh SET name = COALESCE(%s, name), gender = %s, start_date = %s, teaches_quran = %s, teaches_fiqh = %s WHERE id = %s RETURNING *"
        cursor.execute(sheikh_query, (data.get('name'), data['gender'], data['start_date'], data['teaches_quran'], data['teaches_fiqh'], sheikh_id))
        updated_sheikh = cursor.fetchone()
        
        conn.commit()
        cursor.close()
        conn.close()
        return updated_sheikh
    except Exception as e:
        print(f"Error updating sheikh: {e}")
        return None

# DELETE SHEIKH
def delete_sheikh(sheikh_id): 
    try:
        conn = psycopg2.connect(
            host=IP_ADDRESS,
            database=DATABASE_NAME,
            user=USER_NAME,
            password=DATABASE_PASSWORD
        )
        cursor = conn.cursor()
        query = "DELETE FROM sheikh WHERE id = %s RETURNING *"
        cursor.execute(query, (sheikh_id,))
        deleted_sheikh = cursor.fetchone()
        conn.commit()
        cursor.close()
        conn.close()
        return deleted_sheikh
    except Exception as e:
        print(f"Error deleting sheikh: {e}")
        return None

# GET SHEIKHS NUMBER 
def get_sheikhs_number():
    try:
        conn = psycopg2.connect(
            host=IP_ADDRESS,
            database=DATABASE_NAME,
            user=USER_NAME,
            password=DATABASE_PASSWORD
        )
        cursor = conn.cursor()
        query = "SELECT COUNT(*) FROM sheikh"
        cursor.execute(query)
        count = cursor.fetchone()[0]
        cursor.close()
        conn.close()
        return count
    except Exception as e:
        print(f"Error fetching sheikhs number: {e}")
        return None

# BRANCH MANAGEMENT QUERIES
# GET ALL BRANCHES
def get_all_branches():
    try:
        conn = psycopg2.connect(
            host=IP_ADDRESS,
            database=DATABASE_NAME,
            user=USER_NAME,
            password=DATABASE_PASSWORD
        )
        cursor = conn.cursor()
        query = "SELECT * FROM branch"
        cursor.execute(query)
        branches = cursor.fetchall()
        cursor.close()
        conn.close()
        return branches
    except Exception as e:
        print(f"Error fetching all branches: {e}")
        return None

# GET BRANCH BY ID
def get_branch_by_id(branch_id):
    try:
        conn = psycopg2.connect(
            host=IP_ADDRESS,
            database=DATABASE_NAME,
            user=USER_NAME,
            password=DATABASE_PASSWORD
        )
        cursor = conn.cursor()
        query = "SELECT * FROM branch WHERE id = %s"
        cursor.execute(query, (branch_id,))
        branch = cursor.fetchone()
        cursor.close()
        conn.close()
        return branch
    except Exception as e:
        print(f"Error fetching branch by ID: {e}")
        return None

# ADD BRANCH
def add_branch(branch_data):
    try:
        conn = psycopg2.connect(
            host=IP_ADDRESS,
            database=DATABASE_NAME,
            user=USER_NAME,
            password=DATABASE_PASSWORD
        )
        cursor = conn.cursor()
        query = "INSERT INTO branch (name, address, phone) VALUES (%s, %s, %s) RETURNING *"
        cursor.execute(query, (branch_data['name'], branch_data['address'], branch_data['phone']))
        branch = cursor.fetchone()
        conn.commit()
        cursor.close()
        conn.close()
        return branch
    except Exception as e:
        print(f"Error adding branch: {e}")
        return None

# UPDATE BRANCH
def update_branch(branch_id, branch_data):
    try:
        conn = psycopg2.connect(
            host=IP_ADDRESS,
            database=DATABASE_NAME,
            user=USER_NAME,
            password=DATABASE_PASSWORD
        )
        cursor = conn.cursor()
        query = "UPDATE branch SET name = %s, address = %s, phone = %s WHERE id = %s RETURNING *"
        cursor.execute(query, (branch_data['name'], branch_data['address'], branch_data['phone'], branch_id))
        updated_branch = cursor.fetchone()
        conn.commit()
        cursor.close()
        conn.close()
        return updated_branch
    except Exception as e:
        print(f"Error updating branch: {e}")
        return None

# DELETE BRANCH
def delete_branch(branch_id):
    try:
        conn = psycopg2.connect(
            host=IP_ADDRESS,
            database=DATABASE_NAME,
            user=USER_NAME,
            password=DATABASE_PASSWORD
        )
        cursor = conn.cursor()
        query = "DELETE FROM branch WHERE id = %s RETURNING *"
        cursor.execute(query, (branch_id,))
        deleted_branch = cursor.fetchone()
        conn.commit()
        cursor.close()
        conn.close()
        return deleted_branch
    except Exception as e:
        print(f"Error deleting branch: {e}")
        return None

# GET BRANCHES NUMBER
def get_branches_number():
    try:
        conn = psycopg2.connect(
            host=IP_ADDRESS,
            database=DATABASE_NAME,
            user=USER_NAME,
            password=DATABASE_PASSWORD
        )
        cursor = conn.cursor()
        query = "SELECT COUNT(*) FROM branch"
        cursor.execute(query)
        count = cursor.fetchone()[0]
        cursor.close()
        conn.close()
        return count
    except Exception as e:
        print(f"Error fetching branches number: {e}")
        return None

# HALAQAS MANAGEMENT QUERIES
# GET ALL HALAQAS
def get_all_halaqas():
    try:
        conn = psycopg2.connect(
            host=IP_ADDRESS,
            database=DATABASE_NAME,
            user=USER_NAME,
            password=DATABASE_PASSWORD
        )
        cursor = conn.cursor()
        query = "SELECT * FROM halaqa"
        cursor.execute(query)
        halaqas = cursor.fetchall()
        cursor.close()
        conn.close()
        return halaqas
    except Exception as e:
        print(f"Error fetching all halaqas: {e}")
        return None

# GET HALAQA BY ID
def get_halaqa_by_id(halaqa_id):
    try:
        conn = psycopg2.connect(
            host=IP_ADDRESS,
            database=DATABASE_NAME,
            user=USER_NAME,
            password=DATABASE_PASSWORD
        )
        cursor = conn.cursor()
        query = "SELECT * FROM halaqa WHERE id = %s"
        cursor.execute(query, (halaqa_id,))
        halaqa = cursor.fetchone()
        cursor.close()
        conn.close()
        return halaqa
    except Exception as e:
        print(f"Error fetching halaqa by ID: {e}")
        return None

# GET HALAQAS BY SHEIKH ID
def get_halaqas_by_sheikh_id(sheikh_id):
    try:
        conn = psycopg2.connect(
            host=IP_ADDRESS,
            database=DATABASE_NAME,
            user=USER_NAME,
            password=DATABASE_PASSWORD
        )
        cursor = conn.cursor()
        query = "SELECT * FROM halaqa WHERE sheikh_id = %s"
        cursor.execute(query, (sheikh_id,))
        halaqas = cursor.fetchall()
        cursor.close()
        conn.close()
        return halaqas
    except Exception as e:
        print(f"Error fetching halaqas by sheikh ID: {e}")
        return None

# ADD HALAQA
def add_halaqa(halaqa_data):
    try:
        conn = psycopg2.connect(
            host=IP_ADDRESS,
            database=DATABASE_NAME,
            user=USER_NAME,
            password=DATABASE_PASSWORD
        )
        cursor = conn.cursor()
        query = "INSERT INTO halaqa (name,type,sheikh_id,min_age, max_age, branch_id) VALUES (%s, %s, %s, %s, %s, %s) RETURNING *"
        cursor.execute(query, (halaqa_data['name'], halaqa_data['type'], halaqa_data['sheikh_id'], halaqa_data['min_age'], halaqa_data['max_age'], halaqa_data['branch_id']))
        halaqa = cursor.fetchone()
        conn.commit()
        cursor.close()
        conn.close()
        return halaqa
    except Exception as e:
        print(f"Error adding halaqa: {e}")
        return None

# UPDATE HALAQA
def update_halaqa(halaqa_id, halaqa_data):
    try:
        conn = psycopg2.connect(
            host=IP_ADDRESS,
            database=DATABASE_NAME,
            user=USER_NAME,
            password=DATABASE_PASSWORD
        )
        cursor = conn.cursor()
        query = "UPDATE halaqa SET name = %s, type = %s, sheikh_id = %s, min_age = %s, max_age = %s, branch_id = %s WHERE id = %s RETURNING *"
        cursor.execute(query, (halaqa_data['name'], halaqa_data['type'], halaqa_data['sheikh_id'], halaqa_data['min_age'], halaqa_data['max_age'], halaqa_data['branch_id'], halaqa_id))
        updated_halaqa = cursor.fetchone()
        conn.commit()
        cursor.close()
        conn.close()
        return updated_halaqa
    except Exception as e:
        print(f"Error updating halaqa: {e}")
        return None

# DELETE HALAQA
def delete_halaqa(halaqa_id):
    try:
        conn = psycopg2.connect(
            host=IP_ADDRESS,
            database=DATABASE_NAME,
            user=USER_NAME,
            password=DATABASE_PASSWORD
        )
        cursor = conn.cursor()
        query = "DELETE FROM halaqa WHERE id = %s RETURNING *"
        cursor.execute(query, (halaqa_id,))
        deleted_halaqa = cursor.fetchone()
        conn.commit()
        cursor.close()
        conn.close()
        return deleted_halaqa
    except Exception as e:
        print(f"Error deleting halaqa: {e}")
        return None
    
# GET HALAQAS NUMBER
def get_halaqas_number():
    try:
        conn = psycopg2.connect(
            host=IP_ADDRESS,
            database=DATABASE_NAME,
            user=USER_NAME,
            password=DATABASE_PASSWORD
        )
        cursor = conn.cursor()
        query = "SELECT COUNT(*) FROM halaqa"
        cursor.execute(query)
        count = cursor.fetchone()[0]
        cursor.close()
        conn.close()
        return count
    except Exception as e:
        print(f"Error fetching halaqas number: {e}")
        return None

# SESSION MANAGEMENT QUERIES
# GET ALL SESSIONS
def get_all_sessions():
    try:
        conn = psycopg2.connect(
            host=IP_ADDRESS,
            database=DATABASE_NAME,
            user=USER_NAME,
            password=DATABASE_PASSWORD
        )
        cursor = conn.cursor()
        query = "SELECT * FROM session"
        cursor.execute(query)
        sessions = cursor.fetchall()
        cursor.close()
        conn.close()
        return sessions
    except Exception as e:
        print(f"Error fetching all sessions: {e}")
        return None

# GET SESSION BY ID
def get_session_by_id(session_no):
    try:
        conn = psycopg2.connect(
            host=IP_ADDRESS,
            database=DATABASE_NAME,
            user=USER_NAME,
            password=DATABASE_PASSWORD
        )
        cursor = conn.cursor()
        query = "SELECT * FROM session WHERE session_no = %s"
        cursor.execute(query, (session_no,))
        session = cursor.fetchone()
        cursor.close()
        conn.close()
        return session
    except Exception as e:
        print(f"Error fetching session by ID: {e}")
        return None

# GET SESSIONS BY HALAQA ID
def get_sessions_by_halaqa_id(halaqa_id):
    try:
        conn = psycopg2.connect(
            host=IP_ADDRESS,
            database=DATABASE_NAME,
            user=USER_NAME,
            password=DATABASE_PASSWORD
        )
        cursor = conn.cursor()
        query = "SELECT * FROM session WHERE halaqa_id = %s"
        cursor.execute(query, (halaqa_id,))
        sessions = cursor.fetchall()
        cursor.close()
        conn.close()
        return sessions
    except Exception as e:
        print(f"Error fetching sessions by halaqa ID: {e}")
        return None

# ADD SESSION
def add_session(session_data):
    try:
        conn = psycopg2.connect(
            host=IP_ADDRESS,
            database=DATABASE_NAME,
            user=USER_NAME,
            password=DATABASE_PASSWORD
        )
        cursor = conn.cursor()
        query = "INSERT INTO session (halaqa_id, session_no, start_time, end_time, capacity) VALUES (%s, %s, %s, %s, %s) RETURNING *"
        cursor.execute(query, (session_data['halaqa_id'], session_data['session_no'], session_data['start_time'], session_data['end_time'], session_data['capacity']))
        session = cursor.fetchone()
        conn.commit()
        cursor.close()
        conn.close()
        return session
    except Exception as e:
        print(f"Error adding session: {e}")
        return None

# UPDATE SESSION
def update_session(session_no, session_data):
    try:
        conn = psycopg2.connect(
            host=IP_ADDRESS,
            database=DATABASE_NAME,
            user=USER_NAME,
            password=DATABASE_PASSWORD
        )
        cursor = conn.cursor()
        query = "UPDATE session SET halaqa_id = %s, session_no = %s, start_time = %s, end_time = %s, capacity = %s WHERE session_no = %s RETURNING *"
        cursor.execute(query, (session_data['halaqa_id'], session_data['session_no'], session_data['start_time'], session_data['end_time'], session_data['capacity'], session_no))
        updated_session = cursor.fetchone()
        conn.commit()
        cursor.close()
        conn.close()
        return updated_session
    except Exception as e:
        print(f"Error updating session: {e}")
        return None

# DELETE SESSION
def delete_session(session_no):
    try:
        conn = psycopg2.connect(
            host=IP_ADDRESS,
            database=DATABASE_NAME,
            user=USER_NAME,
            password=DATABASE_PASSWORD
        )
        cursor = conn.cursor()
        query = "DELETE FROM session WHERE session_no = %s RETURNING *"
        cursor.execute(query, (session_no,))
        deleted_session = cursor.fetchone()
        conn.commit()
        cursor.close()
        conn.close()
        return deleted_session
    except Exception as e:
        print(f"Error deleting session: {e}")
        return None

# ATTENDANCE MANAGEMENT QUERIES
# GET ALL ATTENDANCE 
def get_all_attendance():
    try: 
        conn = psycopg2.connect(
                    host=IP_ADDRESS,
                    database=DATABASE_NAME,
                    user=USER_NAME,
                    password=DATABASE_PASSWORD
                )
        cursor = conn.cursor()
        query = "SELECT * FROM attendance"
        cursor.execute(query)
        attendance = cursor.fetchall()
        cursor.close()
        conn.close()
        return attendance
    except Exception as e:
        print(f"Error fetching all attendance: {e}")
        return None

# GET ATTENDANCE BY STUDENT
def get_attendance_by_student(student_id):
    try:
        conn = psycopg2.connect(
                    host=IP_ADDRESS,
                    database=DATABASE_NAME,
                    user=USER_NAME,
                    password=DATABASE_PASSWORD
                )
        cursor = conn.cursor()
        query = "SELECT * FROM attendance WHERE student_id = %s"
        cursor.execute(query, (student_id,))
        attendance = cursor.fetchall()
        cursor.close()
        conn.close()
        return attendance
    except Exception as e:
        print(f"Error fetching attendance by student: {e}")
        return None
    
# GET ATTENDANCE BY SESSION
def get_attendance_by_session(session_no):
    try:
        conn = psycopg2.connect(
                    host=IP_ADDRESS,
                    database=DATABASE_NAME,
                    user=USER_NAME,
                    password=DATABASE_PASSWORD
                )
        cursor = conn.cursor()
        query = "SELECT * FROM attendance WHERE session_no = %s"
        cursor.execute(query, (session_no,))
        attendance = cursor.fetchall()
        cursor.close()
        conn.close()
        return attendance
    except Exception as e:
        print(f"Error fetching attendance by session: {e}")
        return None

# ADD ATTENDANCE
def add_attendance(attendance_data):
    try:
        conn = psycopg2.connect(
                    host=IP_ADDRESS,
                    database=DATABASE_NAME,
                    user=USER_NAME,
                    password=DATABASE_PASSWORD
                )
        cursor = conn.cursor()
        query = "INSERT INTO attendance (student_id,halaqa_id, session_no,attendance_date, attendance, pages_memorized) VALUES (%s, %s, %s, %s, %s, %s) RETURNING *"
        cursor.execute(query, (attendance_data['student_id'], attendance_data['halaqa_id'], attendance_data['session_no'], attendance_data['attendance_date'], attendance_data['attendance'], attendance_data['pages_memorized']))
        attendance = cursor.fetchone()
        conn.commit()
        cursor.close()
        conn.close()
        return attendance
    except Exception as e:
        print(f"Error adding attendance: {e}")
        return None

# UPDATE ATTENDANCE
def update_attendance(attendance_id, attendance_data):
    try:
        conn = psycopg2.connect(
                    host=IP_ADDRESS,
                    database=DATABASE_NAME,
                    user=USER_NAME,
                    password=DATABASE_PASSWORD
                )
        cursor = conn.cursor()
        query = "UPDATE attendance SET student_id = %s, halaqa_id = %s, session_no = %s, attendance_date = %s, attendance = %s, pages_memorized = %s WHERE id = %s RETURNING *"
        cursor.execute(query, (attendance_data['student_id'], attendance_data['halaqa_id'], attendance_data['session_no'], attendance_data['attendance_date'], attendance_data['attendance'], attendance_data['pages_memorized'], attendance_id))
        updated_attendance = cursor.fetchone()
        conn.commit()
        cursor.close()
        conn.close()
        return updated_attendance
    except Exception as e:
        print(f"Error updating attendance: {e}")
        return None

# GET ATTENDANCE STATISTICS
def get_attendance_statistics():
    try:
        conn = psycopg2.connect(
                    host=IP_ADDRESS,
                    database=DATABASE_NAME,
                    user=USER_NAME,
                    password=DATABASE_PASSWORD
                )
        cursor = conn.cursor()
        query = "SELECT COUNT(*) AS total_attendance, SUM(CASE WHEN attendance THEN 1 ELSE 0 END) AS present_count, SUM(CASE WHEN NOT attendance THEN 1 ELSE 0 END) AS absent_count FROM attendance"
        cursor.execute(query)
        statistics = cursor.fetchone()
        cursor.close()
        conn.close()
        return statistics
    except Exception as e:
        print(f"Error fetching attendance statistics: {e}")
        return None

# EXAMS & RESULTS MANAGEMENT QUERIES
# GET ALL EXAMS
def get_all_exams():
    try:
        conn = psycopg2.connect(
                    host=IP_ADDRESS,
                    database=DATABASE_NAME,
                    user=USER_NAME,
                    password=DATABASE_PASSWORD
                )
        cursor = conn.cursor()
        query = "SELECT * FROM exam"
        cursor.execute(query)
        exams = cursor.fetchall()
        cursor.close()
        conn.close()
        return exams
    except Exception as e:
        print(f"Error fetching all exams: {e}")
        return None

# GET EXAM BY ID
def get_exam_by_id(exam_id):
    try:
        conn = psycopg2.connect(
                    host=IP_ADDRESS,
                    database=DATABASE_NAME,
                    user=USER_NAME,
                    password=DATABASE_PASSWORD
                )
        cursor = conn.cursor()
        query = "SELECT * FROM exam WHERE id = %s"
        cursor.execute(query, (exam_id,))
        exam = cursor.fetchone()
        cursor.close()
        conn.close()
        return exam
    except Exception as e:
        print(f"Error fetching exam by ID: {e}")
        return None

# ADD EXAM
def add_exam(exam_data):
    try:
        conn = psycopg2.connect(
            host = IP_ADDRESS,
            databasa= DATABASE_NAME,
            user= USER_NAME,
            password= DATABASE_PASSWORD
        )
        cursor = conn.cursor()
        query = "INSERT INTO exam (exam_date, type, mentor_score, sheikh_id) VALUES (%s, %s, %s, %s) RETURNING *"
        cursor.execute(query, (exam_data['exam_date'], exam_data['type'], exam_data['mentor_score'], exam_data['sheikh_id']))
        exam = cursor.fetchone()
        conn.commit() 
        return exam
    except Exception as e:
        print(f"Error adding exam: {e}")
        return None

# UPDATE EXAM
def update_exam(new_exam):
    try:
        conn = psycopg2.connect(
                    host = IP_ADDRESS,
                    databasa= DATABASE_NAME,
                    user= USER_NAME,
                    password= DATABASE_PASSWORD
                )
        cursor = conn.cursor()
        query = "UPDATE exam SET exam_date = %s, type = %s , mentor_score = %s, sheikh_id = %s WHERE id = %s RETURNING *"
        cursor.execute(query, (new_exam['exam_date'], new_exam['type'], new_exam['mentor_score'], new_exam['sheikh_id'], new_exam['id']))
        updated_exam = cursor.fetchone()
        conn.commit()
        cursor.close()
        conn.close()
        return updated_exam
    except Exception as e:
        print(f"Error updating exam: {e}")
        return None

# DELETE EXAM
def delete_exam(exam_id):
    try:
        conn = psycopg2.connect(
                    host = IP_ADDRESS,
                    databasa= DATABASE_NAME,
                    user= USER_NAME,
                    password= DATABASE_PASSWORD
                )
        cursor = conn.cursor()
        query = "DELETE FROM exam WHERE id = %s RETURNING *"
        cursor.execute(query, (exam_id,))
        deleted_exam = cursor.fetchone()
        conn.commit()
        cursor.close()
        conn.close()
        return deleted_exam
    except Exception as e:
        print(f"Error deleting exam: {e}")
        return None

# GET EXAMS RESULTS
def get_exams_results():
    try:
        conn = psycopg2.connect(
                    host = IP_ADDRESS,
                    databasa= DATABASE_NAME,
                    user= USER_NAME,
                    password= DATABASE_PASSWORD
                )
        cursor = conn.cursor()
        query = "SELECT first_name, last_name, grade FROM exam_results"
        cursor.execute(query)
        results = cursor.fetchall()
        cursor.close()
        conn.close()
        return results
    except Exception as e:
        print(f"Error fetching exams results: {e}")
        return None