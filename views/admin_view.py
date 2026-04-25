from core.admin_core import add_teacher_to_db, add_student_to_db
from core.security_core import update_user_password, verify_password
from core.analytics_core import generate_financial_report, generate_academic_report, generate_teacher_report 
from database.connection import get_connection
from core.audit_core import log_action

def run_admin_panel():
    print("\n" + "="*40)
    print("   RESTRICTED AREA: ADMIN GATEWAY")
    print("="*40)
    
    username = input("Enter Admin Username: ").strip()
    password = input("Enter Admin Password: ").strip()
    
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT password_hash FROM admins WHERE username = %s", (username,))
    result = cursor.fetchone()
    cursor.close()
    conn.close()
    
    if not result or not verify_password(password, result[0]):
        print("\n>> CRITICAL ALERT: Access Denied. Unauthorized entry attempt blocked.")
        log_action("SYSTEM", 0, f"Failed Admin login attempt for username: {username}")
        return
        
    print("\n>> Authorization accepted. Welcome to the Master Control Board.")
    log_action("Admin", 0, f"Admin '{username}' logged in")

    while True:
        print("\n" + "="*30)
        print("   SECURE ADMIN DASHBOARD")
        print("="*30)
        print("1. Register New Teacher")
        print("2. Enroll New Student")
        print("3. IT Helpdesk: Reset User Password")
        print("4. Data Analytics & Reporting") 
        print("5. Return to Main Menu")
        print("="*30)
        
        choice = input("Select an option (1-5): ").strip()
        
        if choice == '1':
            print("\n--- Teacher Registration ---")
            fname = input("First Name: ").strip()
            lname = input("Last Name: ").strip()
            try:
                salary = float(input("Annual Salary: NGN "))
                success, message = add_teacher_to_db(fname, lname, salary)
                print(f"\n>> {message}")
                if success:
                    log_action("Admin", 0, f"Registered new teacher: {fname} {lname}")
            except ValueError:
                print("\n>> Error: Salary must be a number.")
                
        elif choice == '2':
            print("\n--- Student Enrollment ---")
            fname = input("First Name: ").strip()
            lname = input("Last Name: ").strip()
            success, message = add_student_to_db(fname, lname)
            print(f"\n>> {message}")
            if success:
                log_action("Admin", 0, f"Enrolled new student: {fname} {lname}")
            
        elif choice == '3':
            print("\n--- IT Helpdesk: Password Override ---")
            print("1. Reset Student Password")
            print("2. Reset Teacher Password")
            acc_type = input("Select account type (1-2): ").strip()
            
            table_name = "students" if acc_type == '1' else "teachers" if acc_type == '2' else None
            
            if not table_name:
                print(">> Invalid account type.")
                continue
                
            try:
                user_id = int(input(f"Enter the ID of the {table_name[:-1]} to reset: "))
                new_pass = input("Enter new temporary password: ").strip()
                success, msg = update_user_password(table_name, user_id, new_pass)
                print(f"\n>> SYSTEM OVERRIDE: {msg}")
                if success:
                    log_action("Admin", 0, f"Force-reset password for {table_name[:-1]} ID: {user_id}")
            except ValueError:
                print(">> Error: ID must be a number.")

        elif choice == '4':
            print("\n--- Data Analytics & Reporting ---")
            print("1. Generate Student Financial Report")
            print("2. Generate School Academic Report")
            print("3. Generate Staff HR Report")
            print("4. Cancel")
            
            report_choice = input("Select report to generate (1-4): ").strip()
            
            if report_choice == '1':
                success, message = generate_financial_report()
                print(f"\n>> {message}")
                if success: log_action("Admin", 0, "Downloaded Financial CSV Report")
                    
            elif report_choice == '2':
                success, message = generate_academic_report()
                print(f"\n>> {message}")
                if success: log_action("Admin", 0, "Downloaded Academic CSV Report")
                    
            elif report_choice == '3':
                success, message = generate_teacher_report()
                print(f"\n>> {message}")
                if success: log_action("Admin", 0, "Downloaded Staff HR CSV Report")
                    
            elif report_choice == '4':
                continue
            else:
                print(">> Invalid report selection.")
            
        elif choice == '5':
            print("\nReturning to Main Menu...")
            log_action("Admin", 0, "Logged out")
            break
        else:
            print("\n>> Invalid selection. Please try again.")