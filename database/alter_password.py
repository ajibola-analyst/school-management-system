from database.connection import get_connection
from core.security_core import hash_password

def apply_alter_tables():
    print("System: Initiating Live Database Alteration...")
    conn = get_connection()
    if not conn: 
        print("Error: Could not connect to database.")
        return
        
    cursor = conn.cursor()
    
    try:
        cursor.execute("ALTER TABLE students ADD COLUMN password_hash VARCHAR(255)")
        print(">> SUCCESS: 'password_hash' column added to Students table.")
    except Exception as e:
        print(f">> Students Table Note: {e} (Column may already exist)")

    try:
        cursor.execute("ALTER TABLE teachers ADD COLUMN password_hash VARCHAR(255)")
        print(">> SUCCESS: 'password_hash' column added to Teachers table.")
    except Exception as e:
        print(f">> Teachers Table Note: {e} (Column may already exist)")

    print("\nSystem: Encrypting standard default password...")
    default_hash = hash_password("password123")
    
    cursor.execute("UPDATE students SET password_hash = %s WHERE password_hash IS NULL", (default_hash,))
    students_updated = cursor.rowcount
    
    cursor.execute("UPDATE teachers SET password_hash = %s WHERE password_hash IS NULL", (default_hash,))
    teachers_updated = cursor.rowcount
    
    conn.commit()
    print(f">> SUCCESS: Secured {students_updated} students and {teachers_updated} teachers with the default password.")
    
    cursor.close()
    conn.close()

if __name__ == "__main__":
    from database.connection import initialize_pool
    initialize_pool()
    apply_alter_tables()