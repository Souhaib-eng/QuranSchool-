import psycopg2

try:
    from database.config import DATABASE_NAME, DATABASE_PASSWORD, IP_ADDRESS, PORT, USER_NAME
except ImportError:
    from config import DATABASE_NAME, DATABASE_PASSWORD, IP_ADDRESS, PORT, USER_NAME


# ---------------------------------------------------------------------------
# Connection helper and small utilities
# ---------------------------------------------------------------------------

def _connect():
    return psycopg2.connect(
        host=IP_ADDRESS,
        database=DATABASE_NAME,
        user=USER_NAME,
        password=DATABASE_PASSWORD,
    )


def _split_name(full_name):
    """Split a display name into (first_name, last_name)."""
    parts = (full_name or "").strip().split(None, 1)
    if not parts:
        return None, None
    if len(parts) == 1:
        return parts[0], ""
    return parts[0], parts[1]


def _ensure_enrollment(cursor, person_id, halaqa_id, enrollment_date):
    """Create the enrollment row required by attendance if it is missing."""
    cursor.execute(
        "SELECT 1 FROM enrollment WHERE person_id = %s AND halaqa_id = %s",
        (person_id, halaqa_id),
    )
    if cursor.fetchone() is None:
        cursor.execute(
            "INSERT INTO enrollment (person_id, halaqa_id, enrollment_date) "
            "VALUES (%s, %s, %s)",
            (person_id, halaqa_id, enrollment_date),
        )


# ===========================================================================
# USER ACCOUNT MANAGEMENT QUERIES
# ===========================================================================

# GET USER BY USERNAME
def get_user_by_username(username):
    if len(username) < 3:
        return None
    conn = None
    try:
        conn = _connect()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT user_id, person_id, username, password_hash, role, is_active, "
            "must_change_password, created_at FROM user_account WHERE username = %s",
            (username,),
        )
        user = cursor.fetchone()
        cursor.close()
        return user
    except Exception as e:
        print(f"Error fetching user by username: {e}")
        return None
    finally:
        if conn:
            conn.close()


# GET USER BY ID
def get_user_by_id(user_id):
    conn = None
    try:
        conn = _connect()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT user_id, person_id, username, password_hash, role, is_active, "
            "must_change_password, created_at FROM user_account WHERE user_id = %s",
            (user_id,),
        )
        user = cursor.fetchone()
        cursor.close()
        return user
    except Exception as e:
        print(f"Error fetching user by ID: {e}")
        return None
    finally:
        if conn:
            conn.close()


# GET PERSON BY ID
def get_person_by_id(person_id):
    conn = None
    try:
        conn = _connect()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT person_id, first_name, last_name, birth_date, phone "
            "FROM person WHERE person_id = %s",
            (person_id,),
        )
        person = cursor.fetchone()
        cursor.close()
        return person
    except Exception as e:
        print(f"Error fetching person by ID: {e}")
        return None
    finally:
        if conn:
            conn.close()


# UPDATE PERSON PROFILE
def update_person(person_id, person_data):
    conn = None
    try:
        conn = _connect()
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE person SET first_name = %s, last_name = %s, birth_date = %s, phone = %s "
            "WHERE person_id = %s "
            "RETURNING person_id, first_name, last_name, birth_date, phone",
            (
                person_data["first_name"],
                person_data["last_name"],
                person_data["birth_date"],
                person_data["phone"],
                person_id,
            ),
        )
        person = cursor.fetchone()
        conn.commit()
        cursor.close()
        return person
    except Exception as e:
        if conn:
            conn.rollback()
        print(f"Error updating person: {e}")
        return None
    finally:
        if conn:
            conn.close()


# CREATE USER ACCOUNT
def create_user_account(username, password_hash, person_id, role):
    conn = None
    try:
        if person_id is None:
            return None
        conn = _connect()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO user_account (person_id, username, password_hash, role) "
            "VALUES (%s, %s, %s, %s) RETURNING *",
            (person_id, username, password_hash, str(role).upper()),
        )
        user = cursor.fetchone()
        conn.commit()
        cursor.close()
        return user
    except Exception as e:
        if conn:
            conn.rollback()
        print(f"Error creating user account: {e}")
        return None
    finally:
        if conn:
            conn.close()


# UPDATE USER ACCOUNT USERNAME
def update_user_account_username(user_id, new_username):
    conn = None
    try:
        conn = _connect()
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE user_account SET username = %s WHERE user_id = %s RETURNING *",
            (new_username, user_id),
        )
        updated_user = cursor.fetchone()
        conn.commit()
        cursor.close()
        return updated_user
    except Exception as e:
        if conn:
            conn.rollback()
        print(f"Error updating user account username: {e}")
        return None
    finally:
        if conn:
            conn.close()


# UPDATE USER ACCOUNT PASSWORD
def update_user_account_password(user_id, new_password_hash):
    conn = None
    try:
        conn = _connect()
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE user_account SET password_hash = %s WHERE user_id = %s RETURNING *",
            (new_password_hash, user_id),
        )
        updated_user = cursor.fetchone()
        conn.commit()
        cursor.close()
        return updated_user
    except Exception as e:
        if conn:
            conn.rollback()
        print(f"Error updating user account password: {e}")
        return None
    finally:
        if conn:
            conn.close()


# DEACTIVATE USER ACCOUNT -ADMIN ONLY-
def deactivate_user_account(user_id):
    conn = None
    try:
        conn = _connect()
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE user_account SET is_active = FALSE WHERE user_id = %s RETURNING *",
            (user_id,),
        )
        updated_user = cursor.fetchone()
        conn.commit()
        cursor.close()
        return updated_user
    except Exception as e:
        if conn:
            conn.rollback()
        print(f"Error deactivating user account: {e}")
        return None
    finally:
        if conn:
            conn.close()


# GET ALL USERS -ADMIN ONLY-
def get_all_users():
    conn = None
    try:
        conn = _connect()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT user_id, person_id, username, password_hash, role, is_active, "
            "must_change_password, created_at FROM user_account ORDER BY user_id"
        )
        users = cursor.fetchall()
        cursor.close()
        return users
    except Exception as e:
        print(f"Error fetching all users: {e}")
        return None
    finally:
        if conn:
            conn.close()


# ===========================================================================
# STUDENT MANAGEMENT QUERIES
# ===========================================================================

# GET ALL STUDENTS
def get_all_students():
    conn = None
    try:
        conn = _connect()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT s.person_id, (p.first_name || ' ' || p.last_name) AS name, "
            "s.gender, s.registration_date, s.memorized_hizb "
            "FROM student s JOIN person p ON p.person_id = s.person_id "
            "ORDER BY s.person_id"
        )
        students = cursor.fetchall()
        cursor.close()
        return students
    except Exception as e:
        print(f"Error fetching all students: {e}")
        return None
    finally:
        if conn:
            conn.close()


# GET STUDENT BY ID
def get_student_by_id(student_id):
    conn = None
    try:
        conn = _connect()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT s.person_id, (p.first_name || ' ' || p.last_name) AS name, "
            "s.gender, s.registration_date, s.memorized_hizb "
            "FROM student s JOIN person p ON p.person_id = s.person_id "
            "WHERE s.person_id = %s",
            (student_id,),
        )
        student = cursor.fetchone()
        cursor.close()
        return student
    except Exception as e:
        print(f"Error fetching student by ID: {e}")
        return None
    finally:
        if conn:
            conn.close()


# SEARCH STUDENTS BY NAME
def search_students_by_name(text_input):
    conn = None
    try:
        conn = _connect()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT s.person_id, (p.first_name || ' ' || p.last_name) AS name, "
            "s.gender, s.registration_date, s.memorized_hizb "
            "FROM student s JOIN person p ON p.person_id = s.person_id "
            "WHERE (p.first_name || ' ' || p.last_name) ILIKE %s "
            "ORDER BY s.person_id",
            (f"%{text_input}%",),
        )
        students = cursor.fetchall()
        cursor.close()
        return students
    except Exception as e:
        print(f"Error searching students by name: {e}")
        return None
    finally:
        if conn:
            conn.close()


# ADD STUDENT
def add_student(person_data, student_data):
    conn = None
    try:
        conn = _connect()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO person (first_name, last_name, birth_date, phone) "
            "VALUES (%s, %s, %s, %s) RETURNING person_id",
            (
                person_data["first_name"],
                person_data["last_name"],
                person_data["birth_date"],
                person_data["phone"],
            ),
        )
        person_id = cursor.fetchone()[0]
        cursor.execute(
            "INSERT INTO student (person_id, gender, registration_date, memorized_hizb) "
            "VALUES (%s, %s, %s, %s)",
            (
                person_id,
                student_data["gender"],
                student_data["registration_date"],
                student_data["memorized_hizb"],
            ),
        )
        cursor.execute(
            "SELECT s.person_id, (p.first_name || ' ' || p.last_name) AS name, "
            "s.gender, s.registration_date, s.memorized_hizb "
            "FROM student s JOIN person p ON p.person_id = s.person_id "
            "WHERE s.person_id = %s",
            (person_id,),
        )
        student = cursor.fetchone()
        conn.commit()
        cursor.close()
        return student
    except Exception as e:
        if conn:
            conn.rollback()
        print(f"Error adding student: {e}")
        return None
    finally:
        if conn:
            conn.close()


# UPDATE STUDENT
def update_student(student_id, data):
    conn = None
    try:
        conn = _connect()
        cursor = conn.cursor()
        if data.get("name"):
            first, last = _split_name(data["name"])
            if first is not None:
                cursor.execute(
                    "UPDATE person SET first_name = %s, last_name = %s WHERE person_id = %s",
                    (first, last, student_id),
                )
        cursor.execute(
            "UPDATE student SET gender = %s, registration_date = %s, memorized_hizb = %s "
            "WHERE person_id = %s",
            (
                data["gender"],
                data["registration_date"],
                data["memorized_hizb"],
                student_id,
            ),
        )
        cursor.execute(
            "SELECT s.person_id, (p.first_name || ' ' || p.last_name) AS name, "
            "s.gender, s.registration_date, s.memorized_hizb "
            "FROM student s JOIN person p ON p.person_id = s.person_id "
            "WHERE s.person_id = %s",
            (student_id,),
        )
        updated_student = cursor.fetchone()
        conn.commit()
        cursor.close()
        return updated_student
    except Exception as e:
        if conn:
            conn.rollback()
        print(f"Error updating student: {e}")
        return None
    finally:
        if conn:
            conn.close()


# DELETE STUDENT
def delete_student(student_id):
    conn = None
    try:
        conn = _connect()
        cursor = conn.cursor()
        cursor.execute(
            "DELETE FROM student WHERE person_id = %s RETURNING *",
            (student_id,),
        )
        deleted_student = cursor.fetchone()
        conn.commit()
        cursor.close()
        return deleted_student
    except Exception as e:
        if conn:
            conn.rollback()
        print(f"Error deleting student: {e}")
        return None
    finally:
        if conn:
            conn.close()


# GET STUDENTS NUMBER
def get_students_number():
    conn = None
    try:
        conn = _connect()
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM student")
        count = cursor.fetchone()[0]
        cursor.close()
        return count
    except Exception as e:
        print(f"Error fetching students number: {e}")
        return None
    finally:
        if conn:
            conn.close()


# ===========================================================================
# SHEIKHS MANAGEMENT QUERIES
# ===========================================================================

# GET ALL SHEIKHS
def get_all_sheikhs():
    conn = None
    try:
        conn = _connect()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT sh.person_id, (p.first_name || ' ' || p.last_name) AS name, "
            "sh.start_date, sh.teaches_quran, sh.teaches_fiqh "
            "FROM sheikh sh JOIN person p ON p.person_id = sh.person_id "
            "ORDER BY sh.person_id"
        )
        sheikhs = cursor.fetchall()
        cursor.close()
        return sheikhs
    except Exception as e:
        print(f"Error fetching all sheikhs: {e}")
        return None
    finally:
        if conn:
            conn.close()


# GET SHEIKH BY ID
def get_sheikh_by_id(sheikh_id):
    conn = None
    try:
        conn = _connect()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT sh.person_id, (p.first_name || ' ' || p.last_name) AS name, "
            "sh.start_date, sh.teaches_quran, sh.teaches_fiqh "
            "FROM sheikh sh JOIN person p ON p.person_id = sh.person_id "
            "WHERE sh.person_id = %s",
            (sheikh_id,),
        )
        sheikh = cursor.fetchone()
        cursor.close()
        return sheikh
    except Exception as e:
        print(f"Error fetching sheikh by ID: {e}")
        return None
    finally:
        if conn:
            conn.close()


# SEARCH SHEIKHS BY NAME
def search_sheikhs_by_name(text_input):
    conn = None
    try:
        conn = _connect()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT sh.person_id, (p.first_name || ' ' || p.last_name) AS name, "
            "sh.start_date, sh.teaches_quran, sh.teaches_fiqh "
            "FROM sheikh sh JOIN person p ON p.person_id = sh.person_id "
            "WHERE (p.first_name || ' ' || p.last_name) ILIKE %s "
            "ORDER BY sh.person_id",
            (f"%{text_input}%",),
        )
        sheikhs = cursor.fetchall()
        cursor.close()
        return sheikhs
    except Exception as e:
        print(f"Error searching sheikhs by name: {e}")
        return None
    finally:
        if conn:
            conn.close()


# ADD SHEIKH
def add_sheikh(person_data, sheikh_data):
    conn = None
    try:
        conn = _connect()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO person (first_name, last_name, birth_date, phone) "
            "VALUES (%s, %s, %s, %s) RETURNING person_id",
            (
                person_data["first_name"],
                person_data["last_name"],
                person_data["birth_date"],
                person_data["phone"],
            ),
        )
        person_id = cursor.fetchone()[0]
        cursor.execute(
            "INSERT INTO sheikh (person_id, start_date, teaches_quran, teaches_fiqh) "
            "VALUES (%s, %s, %s, %s)",
            (
                person_id,
                sheikh_data["start_date"],
                bool(sheikh_data["teaches_quran"]),
                bool(sheikh_data["teaches_fiqh"]),
            ),
        )
        cursor.execute(
            "SELECT sh.person_id, (p.first_name || ' ' || p.last_name) AS name, "
            "sh.start_date, sh.teaches_quran, sh.teaches_fiqh "
            "FROM sheikh sh JOIN person p ON p.person_id = sh.person_id "
            "WHERE sh.person_id = %s",
            (person_id,),
        )
        sheikh = cursor.fetchone()
        conn.commit()
        cursor.close()
        return sheikh
    except Exception as e:
        if conn:
            conn.rollback()
        print(f"Error adding sheikh: {e}")
        return None
    finally:
        if conn:
            conn.close()


# UPDATE SHEIKH
def update_sheikh(sheikh_id, data):
    conn = None
    try:
        conn = _connect()
        cursor = conn.cursor()
        if data.get("name"):
            first, last = _split_name(data["name"])
            if first is not None:
                cursor.execute(
                    "UPDATE person SET first_name = %s, last_name = %s WHERE person_id = %s",
                    (first, last, sheikh_id),
                )
        cursor.execute(
            "UPDATE sheikh SET start_date = %s, teaches_quran = %s, teaches_fiqh = %s "
            "WHERE person_id = %s",
            (
                data["start_date"],
                bool(data["teaches_quran"]),
                bool(data["teaches_fiqh"]),
                sheikh_id,
            ),
        )
        cursor.execute(
            "SELECT sh.person_id, (p.first_name || ' ' || p.last_name) AS name, "
            "sh.start_date, sh.teaches_quran, sh.teaches_fiqh "
            "FROM sheikh sh JOIN person p ON p.person_id = sh.person_id "
            "WHERE sh.person_id = %s",
            (sheikh_id,),
        )
        updated_sheikh = cursor.fetchone()
        conn.commit()
        cursor.close()
        return updated_sheikh
    except Exception as e:
        if conn:
            conn.rollback()
        print(f"Error updating sheikh: {e}")
        return None
    finally:
        if conn:
            conn.close()


# DELETE SHEIKH
def delete_sheikh(sheikh_id):
    conn = None
    try:
        conn = _connect()
        cursor = conn.cursor()
        cursor.execute(
            "DELETE FROM sheikh WHERE person_id = %s RETURNING *",
            (sheikh_id,),
        )
        deleted_sheikh = cursor.fetchone()
        conn.commit()
        cursor.close()
        return deleted_sheikh
    except Exception as e:
        if conn:
            conn.rollback()
        print(f"Error deleting sheikh: {e}")
        return None
    finally:
        if conn:
            conn.close()


# GET SHEIKHS NUMBER
def get_sheikhs_number():
    conn = None
    try:
        conn = _connect()
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM sheikh")
        count = cursor.fetchone()[0]
        cursor.close()
        return count
    except Exception as e:
        print(f"Error fetching sheikhs number: {e}")
        return None
    finally:
        if conn:
            conn.close()


# ===========================================================================
# BRANCH MANAGEMENT QUERIES
# ===========================================================================

# GET ALL BRANCHES
def get_all_branches():
    conn = None
    try:
        conn = _connect()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT branch_id, name, address, phone FROM branch ORDER BY branch_id"
        )
        branches = cursor.fetchall()
        cursor.close()
        return branches
    except Exception as e:
        print(f"Error fetching all branches: {e}")
        return None
    finally:
        if conn:
            conn.close()


# GET BRANCH BY ID
def get_branch_by_id(branch_id):
    conn = None
    try:
        conn = _connect()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT branch_id, name, address, phone FROM branch WHERE branch_id = %s",
            (branch_id,),
        )
        branch = cursor.fetchone()
        cursor.close()
        return branch
    except Exception as e:
        print(f"Error fetching branch by ID: {e}")
        return None
    finally:
        if conn:
            conn.close()


# ADD BRANCH
def add_branch(branch_data):
    conn = None
    try:
        conn = _connect()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO branch (name, address, phone) VALUES (%s, %s, %s) RETURNING *",
            (branch_data["name"], branch_data["address"], branch_data["phone"]),
        )
        branch = cursor.fetchone()
        conn.commit()
        cursor.close()
        return branch
    except Exception as e:
        if conn:
            conn.rollback()
        print(f"Error adding branch: {e}")
        return None
    finally:
        if conn:
            conn.close()


# UPDATE BRANCH
def update_branch(branch_id, branch_data):
    conn = None
    try:
        conn = _connect()
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE branch SET name = %s, address = %s, phone = %s "
            "WHERE branch_id = %s RETURNING *",
            (branch_data["name"], branch_data["address"], branch_data["phone"], branch_id),
        )
        updated_branch = cursor.fetchone()
        conn.commit()
        cursor.close()
        return updated_branch
    except Exception as e:
        if conn:
            conn.rollback()
        print(f"Error updating branch: {e}")
        return None
    finally:
        if conn:
            conn.close()


# DELETE BRANCH
def delete_branch(branch_id):
    conn = None
    try:
        conn = _connect()
        cursor = conn.cursor()
        cursor.execute(
            "DELETE FROM branch WHERE branch_id = %s RETURNING *",
            (branch_id,),
        )
        deleted_branch = cursor.fetchone()
        conn.commit()
        cursor.close()
        return deleted_branch
    except Exception as e:
        if conn:
            conn.rollback()
        print(f"Error deleting branch: {e}")
        return None
    finally:
        if conn:
            conn.close()


# GET BRANCHES NUMBER
def get_branches_number():
    conn = None
    try:
        conn = _connect()
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM branch")
        count = cursor.fetchone()[0]
        cursor.close()
        return count
    except Exception as e:
        print(f"Error fetching branches number: {e}")
        return None
    finally:
        if conn:
            conn.close()


# ===========================================================================
# HALAQAS MANAGEMENT QUERIES
# ===========================================================================

# GET ALL HALAQAS
def get_all_halaqas():
    conn = None
    try:
        conn = _connect()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT halaqa_id, name, type, min_age, max_age, person_id, branch_id "
            "FROM halaqa ORDER BY halaqa_id"
        )
        halaqas = cursor.fetchall()
        cursor.close()
        return halaqas
    except Exception as e:
        print(f"Error fetching all halaqas: {e}")
        return None
    finally:
        if conn:
            conn.close()


# GET HALAQA BY ID
def get_halaqa_by_id(halaqa_id):
    conn = None
    try:
        conn = _connect()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT halaqa_id, name, type, min_age, max_age, person_id, branch_id "
            "FROM halaqa WHERE halaqa_id = %s",
            (halaqa_id,),
        )
        halaqa = cursor.fetchone()
        cursor.close()
        return halaqa
    except Exception as e:
        print(f"Error fetching halaqa by ID: {e}")
        return None
    finally:
        if conn:
            conn.close()


# GET HALAQAS BY SHEIKH ID (sheikh id is person_id)
def get_halaqas_by_sheikh_id(sheikh_id):
    conn = None
    try:
        conn = _connect()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT halaqa_id, name, type, min_age, max_age, person_id, branch_id "
            "FROM halaqa WHERE person_id = %s ORDER BY halaqa_id",
            (sheikh_id,),
        )
        halaqas = cursor.fetchall()
        cursor.close()
        return halaqas
    except Exception as e:
        print(f"Error fetching halaqas by sheikh ID: {e}")
        return None
    finally:
        if conn:
            conn.close()


# ADD HALAQA
def add_halaqa(halaqa_data):
    conn = None
    try:
        person_id = halaqa_data.get("person_id", halaqa_data.get("sheikh_id"))
        conn = _connect()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO halaqa (name, type, min_age, max_age, person_id, branch_id) "
            "VALUES (%s, %s, %s, %s, %s, %s) RETURNING *",
            (
                halaqa_data["name"],
                halaqa_data["type"],
                halaqa_data["min_age"],
                halaqa_data["max_age"],
                person_id,
                halaqa_data["branch_id"],
            ),
        )
        halaqa = cursor.fetchone()
        conn.commit()
        cursor.close()
        return halaqa
    except Exception as e:
        if conn:
            conn.rollback()
        print(f"Error adding halaqa: {e}")
        return None
    finally:
        if conn:
            conn.close()


# UPDATE HALAQA
def update_halaqa(halaqa_id, halaqa_data):
    conn = None
    try:
        person_id = halaqa_data.get("person_id", halaqa_data.get("sheikh_id"))
        conn = _connect()
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE halaqa SET name = %s, type = %s, min_age = %s, max_age = %s, "
            "person_id = %s, branch_id = %s WHERE halaqa_id = %s RETURNING *",
            (
                halaqa_data["name"],
                halaqa_data["type"],
                halaqa_data["min_age"],
                halaqa_data["max_age"],
                person_id,
                halaqa_data["branch_id"],
                halaqa_id,
            ),
        )
        updated_halaqa = cursor.fetchone()
        conn.commit()
        cursor.close()
        return updated_halaqa
    except Exception as e:
        if conn:
            conn.rollback()
        print(f"Error updating halaqa: {e}")
        return None
    finally:
        if conn:
            conn.close()


# DELETE HALAQA
def delete_halaqa(halaqa_id):
    conn = None
    try:
        conn = _connect()
        cursor = conn.cursor()
        cursor.execute(
            "DELETE FROM halaqa WHERE halaqa_id = %s RETURNING *",
            (halaqa_id,),
        )
        deleted_halaqa = cursor.fetchone()
        conn.commit()
        cursor.close()
        return deleted_halaqa
    except Exception as e:
        if conn:
            conn.rollback()
        print(f"Error deleting halaqa: {e}")
        return None
    finally:
        if conn:
            conn.close()


# GET HALAQAS NUMBER
def get_halaqas_number():
    conn = None
    try:
        conn = _connect()
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM halaqa")
        count = cursor.fetchone()[0]
        cursor.close()
        return count
    except Exception as e:
        print(f"Error fetching halaqas number: {e}")
        return None
    finally:
        if conn:
            conn.close()


# ===========================================================================
# SESSION MANAGEMENT QUERIES
# ===========================================================================

# GET ALL SESSIONS
def get_all_sessions():
    conn = None
    try:
        conn = _connect()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT halaqa_id, session_no, start_time, end_time, capacity "
            "FROM session ORDER BY halaqa_id, session_no"
        )
        sessions = cursor.fetchall()
        cursor.close()
        return sessions
    except Exception as e:
        print(f"Error fetching all sessions: {e}")
        return None
    finally:
        if conn:
            conn.close()


# GET SESSION BY ID
def get_session_by_id(halaqa_id, session_no=None):
    conn = None
    try:
        conn = _connect()
        cursor = conn.cursor()
        if session_no is None:
            # Backwards-compatible lookup by the globally unique number
            cursor.execute(
                "SELECT halaqa_id, session_no, start_time, end_time, capacity "
                "FROM session WHERE session_no = %s",
                (halaqa_id,),
            )
        else:
            cursor.execute(
                "SELECT halaqa_id, session_no, start_time, end_time, capacity "
                "FROM session WHERE halaqa_id = %s AND session_no = %s",
                (halaqa_id, session_no),
            )
        session = cursor.fetchone()
        cursor.close()
        return session
    except Exception as e:
        print(f"Error fetching session by ID: {e}")
        return None
    finally:
        if conn:
            conn.close()


# GET SESSIONS BY HALAQA ID
def get_sessions_by_halaqa_id(halaqa_id):
    conn = None
    try:
        conn = _connect()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT halaqa_id, session_no, start_time, end_time, capacity "
            "FROM session WHERE halaqa_id = %s ORDER BY session_no",
            (halaqa_id,),
        )
        sessions = cursor.fetchall()
        cursor.close()
        return sessions
    except Exception as e:
        print(f"Error fetching sessions by halaqa ID: {e}")
        return None
    finally:
        if conn:
            conn.close()


# ADD SESSION
def add_session(session_data):
    conn = None
    try:
        conn = _connect()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO session (halaqa_id, session_no, start_time, end_time, capacity) "
            "VALUES (%s, %s, %s, %s, %s) RETURNING *",
            (
                session_data["halaqa_id"],
                session_data["session_no"],
                session_data["start_time"],
                session_data["end_time"],
                session_data["capacity"],
            ),
        )
        session = cursor.fetchone()
        conn.commit()
        cursor.close()
        return session
    except Exception as e:
        if conn:
            conn.rollback()
        print(f"Error adding session: {e}")
        return None
    finally:
        if conn:
            conn.close()


# UPDATE SESSION (key is halaqa_id + session_no)
def update_session(halaqa_id, session_no, session_data=None):
    conn = None
    try:
        conn = _connect()
        cursor = conn.cursor()
        if session_data is None:
            # Backwards-compatible signature: update_session(session_no, data)
            session_data = session_no
            old_session_no = halaqa_id
            cursor.execute(
                "UPDATE session SET halaqa_id = %s, session_no = %s, start_time = %s, "
                "end_time = %s, capacity = %s WHERE session_no = %s RETURNING *",
                (
                    session_data["halaqa_id"],
                    session_data["session_no"],
                    session_data["start_time"],
                    session_data["end_time"],
                    session_data["capacity"],
                    old_session_no,
                ),
            )
        else:
            cursor.execute(
                "UPDATE session SET halaqa_id = %s, session_no = %s, start_time = %s, "
                "end_time = %s, capacity = %s "
                "WHERE halaqa_id = %s AND session_no = %s RETURNING *",
                (
                    session_data["halaqa_id"],
                    session_data["session_no"],
                    session_data["start_time"],
                    session_data["end_time"],
                    session_data["capacity"],
                    halaqa_id,
                    session_no,
                ),
            )
        updated_session = cursor.fetchone()
        conn.commit()
        cursor.close()
        return updated_session
    except Exception as e:
        if conn:
            conn.rollback()
        print(f"Error updating session: {e}")
        return None
    finally:
        if conn:
            conn.close()


# DELETE SESSION (key is halaqa_id + session_no)
def delete_session(halaqa_id, session_no=None):
    conn = None
    try:
        conn = _connect()
        cursor = conn.cursor()
        if session_no is None:
            cursor.execute(
                "DELETE FROM session WHERE session_no = %s RETURNING *",
                (halaqa_id,),
            )
        else:
            cursor.execute(
                "DELETE FROM session WHERE halaqa_id = %s AND session_no = %s RETURNING *",
                (halaqa_id, session_no),
            )
        deleted_session = cursor.fetchone()
        conn.commit()
        cursor.close()
        return deleted_session
    except Exception as e:
        if conn:
            conn.rollback()
        print(f"Error deleting session: {e}")
        return None
    finally:
        if conn:
            conn.close()


# ===========================================================================
# ENROLLMENT QUERIES
# ===========================================================================

# GET ALL ENROLLMENTS
def get_all_enrollments():
    conn = None
    try:
        conn = _connect()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT person_id, halaqa_id, enrollment_date FROM enrollment "
            "ORDER BY person_id, halaqa_id"
        )
        enrollments = cursor.fetchall()
        cursor.close()
        return enrollments
    except Exception as e:
        print(f"Error fetching all enrollments: {e}")
        return None
    finally:
        if conn:
            conn.close()


# ADD ENROLLMENT
def add_enrollment(person_id, halaqa_id, enrollment_date):
    conn = None
    try:
        conn = _connect()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO enrollment (person_id, halaqa_id, enrollment_date) "
            "VALUES (%s, %s, %s) RETURNING *",
            (person_id, halaqa_id, enrollment_date),
        )
        enrollment = cursor.fetchone()
        conn.commit()
        cursor.close()
        return enrollment
    except Exception as e:
        if conn:
            conn.rollback()
        print(f"Error adding enrollment: {e}")
        return None
    finally:
        if conn:
            conn.close()


# ===========================================================================
# ATTENDANCE MANAGEMENT QUERIES
# ===========================================================================

# GET ALL ATTENDANCE
def get_all_attendance():
    conn = None
    try:
        conn = _connect()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT person_id, halaqa_id, session_no, attendance_date, attendance, "
            "pages_memorized FROM attendance "
            "ORDER BY attendance_date DESC, person_id"
        )
        attendance = cursor.fetchall()
        cursor.close()
        return attendance
    except Exception as e:
        print(f"Error fetching all attendance: {e}")
        return None
    finally:
        if conn:
            conn.close()


# GET ATTENDANCE BY STUDENT
def get_attendance_by_student(student_id):
    conn = None
    try:
        conn = _connect()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT person_id, halaqa_id, session_no, attendance_date, attendance, "
            "pages_memorized FROM attendance WHERE person_id = %s "
            "ORDER BY attendance_date DESC",
            (student_id,),
        )
        attendance = cursor.fetchall()
        cursor.close()
        return attendance
    except Exception as e:
        print(f"Error fetching attendance by student: {e}")
        return None
    finally:
        if conn:
            conn.close()


# GET ATTENDANCE BY SESSION
def get_attendance_by_session(session_no):
    conn = None
    try:
        conn = _connect()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT person_id, halaqa_id, session_no, attendance_date, attendance, "
            "pages_memorized FROM attendance WHERE session_no = %s "
            "ORDER BY attendance_date DESC",
            (session_no,),
        )
        attendance = cursor.fetchall()
        cursor.close()
        return attendance
    except Exception as e:
        print(f"Error fetching attendance by session: {e}")
        return None
    finally:
        if conn:
            conn.close()


# ADD ATTENDANCE
def add_attendance(attendance_data):
    conn = None
    try:
        conn = _connect()
        cursor = conn.cursor()
        person_id = attendance_data.get("person_id", attendance_data.get("student_id"))
        halaqa_id = attendance_data["halaqa_id"]
        _ensure_enrollment(cursor, person_id, halaqa_id, attendance_data["attendance_date"])
        cursor.execute(
            "INSERT INTO attendance (person_id, halaqa_id, session_no, attendance_date, "
            "attendance, pages_memorized) VALUES (%s, %s, %s, %s, %s, %s) "
            "RETURNING person_id, halaqa_id, session_no, attendance_date, attendance, "
            "pages_memorized",
            (
                person_id,
                halaqa_id,
                attendance_data["session_no"],
                attendance_data["attendance_date"],
                attendance_data["attendance"],
                attendance_data["pages_memorized"],
            ),
        )
        attendance = cursor.fetchone()
        conn.commit()
        cursor.close()
        return attendance
    except Exception as e:
        if conn:
            conn.rollback()
        print(f"Error adding attendance: {e}")
        return None
    finally:
        if conn:
            conn.close()


# UPDATE ATTENDANCE (key is the four-part primary key of the old row)
def update_attendance(old_attendance, attendance_data):
    conn = None
    try:
        old_person_id, old_halaqa_id, old_session_no, old_date = old_attendance[:4]
        conn = _connect()
        cursor = conn.cursor()
        person_id = attendance_data.get("person_id", attendance_data.get("student_id"))
        halaqa_id = attendance_data["halaqa_id"]
        _ensure_enrollment(cursor, person_id, halaqa_id, attendance_data["attendance_date"])
        cursor.execute(
            "UPDATE attendance SET person_id = %s, halaqa_id = %s, session_no = %s, "
            "attendance_date = %s, attendance = %s, pages_memorized = %s "
            "WHERE person_id = %s AND halaqa_id = %s AND session_no = %s "
            "AND attendance_date = %s "
            "RETURNING person_id, halaqa_id, session_no, attendance_date, attendance, "
            "pages_memorized",
            (
                person_id,
                halaqa_id,
                attendance_data["session_no"],
                attendance_data["attendance_date"],
                attendance_data["attendance"],
                attendance_data["pages_memorized"],
                old_person_id,
                old_halaqa_id,
                old_session_no,
                old_date,
            ),
        )
        updated_attendance = cursor.fetchone()
        conn.commit()
        cursor.close()
        return updated_attendance
    except Exception as e:
        if conn:
            conn.rollback()
        print(f"Error updating attendance: {e}")
        return None
    finally:
        if conn:
            conn.close()


# GET ATTENDANCE STATISTICS
def get_attendance_statistics():
    conn = None
    try:
        conn = _connect()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT COUNT(*), SUM(CASE WHEN attendance THEN 1 ELSE 0 END), "
            "SUM(CASE WHEN NOT attendance THEN 1 ELSE 0 END) FROM attendance"
        )
        statistics = cursor.fetchone()
        cursor.close()
        return statistics
    except Exception as e:
        print(f"Error fetching attendance statistics: {e}")
        return None
    finally:
        if conn:
            conn.close()


# ===========================================================================
# EXAMS & RESULTS MANAGEMENT QUERIES
# ===========================================================================

EXAM_SELECT = (
    "SELECT e.exam_id, e.exam_date, e.mentor_score, e.person_id, "
    "CASE WHEN q.exam_id IS NOT NULL THEN 'QURAN' "
    "     WHEN f.exam_id IS NOT NULL THEN 'FIQH' END AS exam_type, "
    "q.from_hizb, q.to_hizb, f.book_id "
    "FROM exam e "
    "LEFT JOIN quran_exam q ON q.exam_id = e.exam_id "
    "LEFT JOIN fiqh_exam f ON f.exam_id = e.exam_id"
)


# GET ALL EXAMS
def get_all_exams():
    conn = None
    try:
        conn = _connect()
        cursor = conn.cursor()
        cursor.execute(EXAM_SELECT + " ORDER BY e.exam_id")
        exams = cursor.fetchall()
        cursor.close()
        return exams
    except Exception as e:
        print(f"Error fetching all exams: {e}")
        return None
    finally:
        if conn:
            conn.close()


# GET EXAM BY ID
def get_exam_by_id(exam_id):
    conn = None
    try:
        conn = _connect()
        cursor = conn.cursor()
        cursor.execute(EXAM_SELECT + " WHERE e.exam_id = %s", (exam_id,))
        exam = cursor.fetchone()
        cursor.close()
        return exam
    except Exception as e:
        print(f"Error fetching exam by ID: {e}")
        return None
    finally:
        if conn:
            conn.close()


# ADD EXAM
def add_exam(exam_data):
    conn = None
    try:
        conn = _connect()
        cursor = conn.cursor()
        person_id = exam_data.get("person_id", exam_data.get("sheikh_id"))
        exam_type = str(exam_data.get("type", "")).upper()
        cursor.execute(
            "INSERT INTO exam (exam_date, mentor_score, person_id) "
            "VALUES (%s, %s, %s) RETURNING exam_id",
            (
                exam_data["exam_date"],
                exam_data.get("mentor_score"),
                person_id,
            ),
        )
        exam_id = cursor.fetchone()[0]
        if exam_type in ("QURAN", "QURAN_EXAM"):
            cursor.execute(
                "INSERT INTO quran_exam (exam_id, from_hizb, to_hizb) "
                "VALUES (%s, %s, %s)",
                (exam_id, exam_data["from_hizb"], exam_data["to_hizb"]),
            )
        elif exam_type in ("FIQH", "FIQH_EXAM"):
            cursor.execute(
                "INSERT INTO fiqh_exam (exam_id, book_id) VALUES (%s, %s)",
                (exam_id, exam_data["book_id"]),
            )
        else:
            raise ValueError("Exam type must be QURAN or FIQH")
        conn.commit()
        cursor.execute(EXAM_SELECT + " WHERE e.exam_id = %s", (exam_id,))
        exam = cursor.fetchone()
        cursor.close()
        return exam
    except Exception as e:
        if conn:
            conn.rollback()
        print(f"Error adding exam: {e}")
        return None
    finally:
        if conn:
            conn.close()


# UPDATE EXAM
def update_exam(exam_id, new_exam):
    conn = None
    try:
        conn = _connect()
        cursor = conn.cursor()
        person_id = new_exam.get("person_id", new_exam.get("sheikh_id"))
        cursor.execute(
            "UPDATE exam SET exam_date = %s, mentor_score = %s, person_id = %s "
            "WHERE exam_id = %s",
            (
                new_exam["exam_date"],
                new_exam.get("mentor_score"),
                person_id,
                exam_id,
            ),
        )
        if str(new_exam.get("type", "")).upper() in ("QURAN", "QURAN_EXAM"):
            cursor.execute("DELETE FROM fiqh_exam WHERE exam_id = %s", (exam_id,))
            cursor.execute(
                "INSERT INTO quran_exam (exam_id, from_hizb, to_hizb) "
                "VALUES (%s, %s, %s) "
                "ON CONFLICT (exam_id) DO UPDATE SET from_hizb = EXCLUDED.from_hizb, "
                "to_hizb = EXCLUDED.to_hizb",
                (exam_id, new_exam["from_hizb"], new_exam["to_hizb"]),
            )
        elif str(new_exam.get("type", "")).upper() in ("FIQH", "FIQH_EXAM"):
            cursor.execute("DELETE FROM quran_exam WHERE exam_id = %s", (exam_id,))
            cursor.execute(
                "INSERT INTO fiqh_exam (exam_id, book_id) VALUES (%s, %s) "
                "ON CONFLICT (exam_id) DO UPDATE SET book_id = EXCLUDED.book_id",
                (exam_id, new_exam["book_id"]),
            )
        conn.commit()
        cursor.execute(EXAM_SELECT + " WHERE e.exam_id = %s", (exam_id,))
        updated_exam = cursor.fetchone()
        cursor.close()
        return updated_exam
    except Exception as e:
        if conn:
            conn.rollback()
        print(f"Error updating exam: {e}")
        return None
    finally:
        if conn:
            conn.close()


# DELETE EXAM
def delete_exam(exam_id):
    conn = None
    try:
        conn = _connect()
        cursor = conn.cursor()
        cursor.execute(
            "DELETE FROM exam WHERE exam_id = %s RETURNING *",
            (exam_id,),
        )
        deleted_exam = cursor.fetchone()
        conn.commit()
        cursor.close()
        return deleted_exam
    except Exception as e:
        if conn:
            conn.rollback()
        print(f"Error deleting exam: {e}")
        return None
    finally:
        if conn:
            conn.close()


# GET EXAMS RESULTS
def get_exams_results():
    conn = None
    try:
        conn = _connect()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT p.first_name, p.last_name, t.score, t.exam_id "
            "FROM takes t "
            "JOIN student s ON s.person_id = t.person_id "
            "JOIN person p ON p.person_id = s.person_id "
            "JOIN exam e ON e.exam_id = t.exam_id "
            "ORDER BY t.exam_id, t.person_id"
        )
        results = cursor.fetchall()
        cursor.close()
        return results
    except Exception as e:
        print(f"Error fetching exams results: {e}")
        return None
    finally:
        if conn:
            conn.close()
