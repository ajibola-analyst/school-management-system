from core.teacher_core import get_teacher_dashboard_data
from core.security_core import verify_password, update_user_password # NEW IMPORTS
from database.connection import get_connection # NEW IMPORT

def run_teacher_portal():
    print("\n" + "="*40)
    print("   SECURE STAFF PORTAL LOGIN")
    print("="*40)
    
    try:
        teacher_id = int(input("Enter your Teacher ID: ").strip())
        password_attempt = input("Enter your Password: ").strip() # NEW PASSWORD INPUT
    except ValueError:
        print(">> Error: Teacher ID must be a number.")
        return


    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT password_hash FROM teachers WHERE teacher_id = %s", (teacher_id,))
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


    while True:
        data, message = get_teacher_dashboard_data(teacher_id)
        
        if not data:
            print(f">> Access Denied: {message}")
            return

        fname, lname, salary, hire_date = data["profile"]

        print("\n" + "#"*40)
        print(f"   STAFF DASHBOARD: {fname.upper()} {lname.upper()}")
        print("#"*40)
        print("1. View Employment & Salary Info")
        print("2. View Assigned Courses")
        print("3. Change Account Password") # NEW OPTION
        print("4. Log Out")
        
        choice = input("Select an option: ").strip()

        if choice == '1':
            print("\n--- Employment Record ---")
            formatted_date = hire_date.strftime("%B %d, %Y")
            print(f"Date of Hire:   {formatted_date}")
            print(f"Monthly Salary: NGN {salary:,.2f}")

        elif choice == '2':
            print("\n--- Assigned Course Load ---")
            courses = data["courses"]
            if not courses:
                print("You are not currently assigned to any courses.")
            else:
                for c_id, c_name in courses:
                    print(f"Course ID: {c_id} | Subject: {c_name}")

        elif choice == '3':
            print("\n--- Account Security ---")
            old_pass = input("Enter Current Password: ").strip()
            

            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT password_hash FROM teachers WHERE teacher_id = %s", (teacher_id,))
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
                
            success, msg = update_user_password("teachers", teacher_id, new_pass)
            print(f"\n>> {msg}")

        elif choice == '4':
            print("\nLogging out of Staff Portal...")
            break
        else:
            print(">> Invalid selection.")