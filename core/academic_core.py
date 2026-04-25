from database.connection import get_connection

def get_available_courses():
    """Fetches all courses that have questions ready."""
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT DISTINCT c.course_id, c.course_name FROM courses c JOIN questions q ON c.course_id = q.course_id")
        return cursor.fetchall()
    finally:
        if conn: conn.close()

def get_exam_questions(course_id):
    """Fetches all questions for a specific course."""
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT question_id, question_text, option_a, option_b, option_c, correct_option 
            FROM questions WHERE course_id = %s
        """, (course_id,))
        return cursor.fetchall()
    finally:
        if conn: conn.close()

def submit_exam_score(student_id, course_id, score):
    """Saves the final calculated score into the database."""
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO results (student_id, course_id, score) 
            VALUES (%s, %s, %s)
        """, (student_id, course_id, score))
        conn.commit()
        return True, "Score recorded successfully."
    except Exception as e:
        return False, f"Error saving score: {e}"
    finally:
        if conn: conn.close()