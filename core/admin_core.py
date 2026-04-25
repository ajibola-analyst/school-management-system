from database.connection import get_connection

def add_teacher_to_db(first_name, last_name, salary):
    """Securely inserts a new teacher into the database."""
    conn = get_connection()
    if not conn:
        return False, "Failed to connect to the database."
    
    try:
        cursor = conn.cursor()
        sql = """
            INSERT INTO teachers (first_name, last_name, salary) 
            VALUES (%s, %s, %s)
        """
        values = (first_name, last_name, salary)
        
        cursor.execute(sql, values)
        conn.commit() 
        
        return True, f"Teacher {first_name} {last_name} added successfully."
    except Exception as e:
        return False, f"Database Error: {e}"
    finally:
        cursor.close()
        conn.close() 

def add_student_to_db(first_name, last_name):
    """Securely inserts a new student with default fees."""
    conn = get_connection()
    if not conn:
        return False, "Failed to connect to the database."
    
    try:
        cursor = conn.cursor()
        sql = """
            INSERT INTO students (first_name, last_name) 
            VALUES (%s, %s)
        """
        values = (first_name, last_name)
        
        cursor.execute(sql, values)
        conn.commit()
        
        return True, f"Student {first_name} {last_name} enrolled successfully."
    except Exception as e:
        return False, f"Database Error: {e}"
    finally:
        cursor.close()
        conn.close()