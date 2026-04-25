from database.connection import get_connection

def get_student_dashboard_data(student_id):
    """Fetches a student's profile, financial status, and academic results in one go."""
    conn = get_connection()
    if not conn:
        return None, "Database connection failed."

    try:
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT first_name, last_name, total_fees, fees_paid 
            FROM students WHERE student_id = %s
        """, (student_id,))
        student_profile = cursor.fetchone()

        if not student_profile:
            return None, "Student ID not found."


        cursor.execute("""
            SELECT c.course_name, r.score, r.test_date
            FROM results r
            JOIN courses c ON r.course_id = c.course_id
            WHERE r.student_id = %s
            ORDER BY r.test_date DESC
        """, (student_id,))
        academic_results = cursor.fetchall()


        dashboard_data = {
            "profile": student_profile,
            "results": academic_results
        }
        return dashboard_data, "Success"

    except Exception as e:
        return None, f"Database Error: {e}"
    finally:
        cursor.close()
        conn.close()