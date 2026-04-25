from database.connection import get_connection

def get_teacher_dashboard_data(teacher_id):
    """Fetches a teacher's profile, salary, and assigned courses."""
    conn = get_connection()
    if not conn:
        return None, "Database connection failed."

    try:
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT first_name, last_name, salary, hire_date 
            FROM teachers WHERE teacher_id = %s
        """, (teacher_id,))
        teacher_profile = cursor.fetchone()

        if not teacher_profile:
            return None, "Teacher ID not found."

        cursor.execute("""
            SELECT course_id, course_name 
            FROM courses WHERE teacher_id = %s
        """, (teacher_id,))
        assigned_courses = cursor.fetchall()

        dashboard_data = {
            "profile": teacher_profile,
            "courses": assigned_courses
        }
        return dashboard_data, "Success"

    except Exception as e:
        return None, f"Database Error: {e}"
    finally:
        cursor.close()
        conn.close()