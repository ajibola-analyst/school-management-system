import csv
import os
from database.connection import get_connection

def generate_financial_report():
    """Fetches all student balances and saves them to a CSV file."""
    conn = get_connection()
    if not conn: return False, "Database connection failed."

    try:
        cursor = conn.cursor()
        cursor.execute("SELECT student_id, first_name, last_name, total_fees, fees_paid FROM students")
        students = cursor.fetchall()
        
        current_dir = os.path.dirname(os.path.dirname(__file__))
        file_path = os.path.join(current_dir, 'financial_report.csv')
        
        with open(file_path, mode='w', newline='') as file:
            writer = csv.writer(file)
            writer.writerow(['Student ID', 'First Name', 'Last Name', 'Total Fees (NGN)', 'Fees Paid (NGN)', 'Outstanding Balance (NGN)', 'Status'])
            
            for student in students:
                s_id, fname, lname, total, paid = student
                balance = float(total) - float(paid)
                status = "CLEARED" if balance <= 0 else "OWING"
                writer.writerow([s_id, fname, lname, total, paid, balance, status])
                
        return True, f"Report successfully generated at: {file_path}"
    except Exception as e:
        return False, f"Report Generation Error: {e}"
    finally:
        cursor.close()
        conn.close()

def generate_academic_report():
    """Fetches every test result for every student and saves it to a CSV file."""
    conn = get_connection()
    if not conn: return False, "Database connection failed."

    try:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT s.student_id, s.first_name, s.last_name, c.course_name, r.score, r.test_date
            FROM results r
            JOIN students s ON r.student_id = s.student_id
            JOIN courses c ON r.course_id = c.course_id
            ORDER BY s.student_id ASC, r.test_date DESC
        """)
        results = cursor.fetchall()
        
        current_dir = os.path.dirname(os.path.dirname(__file__))
        file_path = os.path.join(current_dir, 'academic_report.csv')
        
        with open(file_path, mode='w', newline='') as file:
            writer = csv.writer(file)
            writer.writerow(['Student ID', 'First Name', 'Last Name', 'Course Subject', 'Score (%)', 'Date Taken'])
            
            for r in results:
                s_id, fname, lname, course, score, date = r
                writer.writerow([s_id, fname, lname, course, score, date.strftime("%Y-%m-%d")])
                
        return True, f"Report successfully generated at: {file_path}"
    except Exception as e:
        return False, f"Report Generation Error: {e}"
    finally:
        cursor.close()
        conn.close()

def generate_teacher_report():
    """Fetches all staff details and their assigned courses into a CSV file."""
    conn = get_connection()
    if not conn: return False, "Database connection failed."

    try:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT t.teacher_id, t.first_name, t.last_name, t.salary, t.hire_date, 
                   GROUP_CONCAT(c.course_name SEPARATOR ', ') as assigned_courses
            FROM teachers t
            LEFT JOIN courses c ON t.teacher_id = c.teacher_id
            GROUP BY t.teacher_id
        """)
        teachers = cursor.fetchall()
        
        current_dir = os.path.dirname(os.path.dirname(__file__))
        file_path = os.path.join(current_dir, 'staff_report.csv')
        
        with open(file_path, mode='w', newline='') as file:
            writer = csv.writer(file)
            writer.writerow(['Teacher ID', 'First Name', 'Last Name', 'Monthly Salary (NGN)', 'Hire Date', 'Assigned Courses'])
            
            for t in teachers:
                t_id, fname, lname, salary, h_date, courses = t
                
                courses_str = courses if courses else "Unassigned"
                writer.writerow([t_id, fname, lname, salary, h_date.strftime("%Y-%m-%d"), courses_str])
                
        return True, f"Report successfully generated at: {file_path}"
    except Exception as e:
        return False, f"Report Generation Error: {e}"
    finally:
        cursor.close()
        conn.close()