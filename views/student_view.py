from core.student_core import get_student_dashboard_data
from core.financial_core import process_fee_payment
from core.academic_core import get_available_courses, get_exam_questions, submit_exam_score
from core.security_core import verify_password, update_user_password
from database.connection import get_connection
from core.audit_core import log_action  # THE INVISIBLE TRACKER

def run_student_portal():
    print("\n" + "="*40)
    print("   SECURE STUDENT PORTAL LOGIN")
    print("="*40)
    
    try:
        student_id = int(input("Enter your Student ID: ").strip())
        password_attempt = input("Enter your Password: ").strip()
    except ValueError:
        print(">> Error: Student ID must be a number.")
        return

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT password_hash FROM students WHERE student_id = %s", (student_id,))
    result = cursor.fetchone()
    cursor.close()
    conn.close()

    if not result or not result[0]:
        print(">> Access Denied: User not found or security clearance missing.")
        return
        
    if not verify_password(password_attempt, result[0]):
        print(">> CRITICAL: Authentication Failed. Incorrect Password.")
        return

    print("\n>> Decryption successful. Access granted.")
    # LOG: Student Logged In
    log_action("Student", student_id, "Logged into Student Portal")
    
    while True:
        data, message = get_student_dashboard_data(student_id)
        if not data:
            print(f">> Access Denied: {message}")
            return

        fname, lname, total_fees, fees_paid = data["profile"]
        balance = float(total_fees) - float(fees_paid)

        print("\n" + "#"*40)
        print(f"   WELCOME, {fname.upper()} {lname.upper()}")
        print("#"*40)
        print("1. View/Pay Financial Status")
        print("2. View Academic Transcript")
        print("3. Take an Examination")
        print("4. Log Out")
        print("5. Change Account Password")
        
        choice = input("Select an option: ").strip()

        if choice == '1':
            print("\n--- Financial Statement ---")
            print(f"Total Tuition:  NGN {float(total_fees):,.2f}")
            print(f"Amount Paid:    NGN {float(fees_paid):,.2f}")
            print(f"Outstanding:    NGN {balance:,.2f}")
            
            if balance == 0:
                print("Status: CLEARED FOR EXAMS")
            else:
                print("Status: PAYMENT REQUIRED")
                pay_choice = input("\nWould you like to make a payment now? (Y/N): ").strip().upper()
                if pay_choice == 'Y':
                    try:
                        amount = float(input("Enter payment amount: NGN "))
                        success, pay_msg = process_fee_payment(student_id, amount)
                        print(f"\n>> {pay_msg}")
                        
                        if success:
                            # LOG: Student Paid Fees
                            log_action("Student", student_id, f"Paid NGN {amount:,.2f} towards tuition")
                    except ValueError:
                        print("\n>> Error: Invalid amount entered.")

        elif choice == '2':
            print("\n--- Academic Transcript ---")
            results = data["results"]
            if not results:
                print("No test results found on your record.")
            else:
                for course_name, score, date in results:
                    formatted_date = date.strftime("%b %d, %Y")
                    print(f"Course: {course_name:<20} | Score: {score:>3}% | Date: {formatted_date}")

        elif choice == '3':
            print("\n--- Automated Examination Center ---")
            courses = get_available_courses()
            
            if not courses:
                print("No examinations are currently available.")
                continue
                
            print("Available Courses:")
            for c_id, c_name in courses:
                print(f"[{c_id}] {c_name}")
                
            try:
                selected_course = int(input("\nEnter the Course ID you want to test in: "))
                if selected_course not in [c[0] for c in courses]:
                    print(">> Invalid Course ID.")
                    continue
                    
                questions = get_exam_questions(selected_course)
                if not questions:
                    print(">> No questions found for this course.")
                    continue
                    
                print(f"\n>> STARTING EXAM... Please answer A, B, or C.")
                correct_answers = 0
                total_questions = len(questions)
                
                for q in questions:
                    q_id, text, opt_a, opt_b, opt_c, correct_opt = q
                    print(f"\nQ: {text}")
                    print(f"   A) {opt_a}")
                    print(f"   B) {opt_b}")
                    print(f"   C) {opt_c}")
                    
                    answer = input("Your Answer: ").strip().upper()
                    if answer == correct_opt.upper():
                        correct_answers += 1
                
                final_score = int((correct_answers / total_questions) * 100)
                print(f"\n>> EXAM COMPLETE! You scored {final_score}% ({correct_answers}/{total_questions}).")
                
                success, submit_msg = submit_exam_score(student_id, selected_course, final_score)
                print(f">> {submit_msg}")
                
                if success:
                    # LOG: Student took an exam
                    log_action("Student", student_id, f"Completed Exam (Course ID: {selected_course}) with score: {final_score}%")

            except ValueError:
                print(">> Error: Please enter a valid number.")

        elif choice == '4':
            print("\nLogging out of Student Portal...")
            # LOG: Student Logged Out
            log_action("Student", student_id, "Logged out")
            break
            
        elif choice == '5':
            print("\n--- Account Security ---")
            old_pass = input("Enter Current Password: ").strip()
            
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT password_hash FROM students WHERE student_id = %s", (student_id,))
            current_hash = cursor.fetchone()[0]
            cursor.close()
            conn.close()
            
            if not verify_password(old_pass, current_hash):
                print(">> Error: Current password incorrect. Cannot change password.")
                continue
                
            new_pass = input("Enter NEW Password: ").strip()
            confirm_pass = input("Confirm NEW Password: ").strip()
            
            if new_pass != confirm_pass:
                print(">> Error: Passwords do not match.")
                continue
                
            if len(new_pass) < 6:
                print(">> Error: Password must be at least 6 characters long.")
                continue
                
            success, msg = update_user_password("students", student_id, new_pass)
            print(f"\n>> {msg}")
            if success:
                log_action("Student", student_id, "Self-service password change successful")
        else:
            print(">> Invalid selection.")