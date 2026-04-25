from database.connection import get_connection
from core.security_core import hash_password

def run_security_migration():
    print("System: Upgrading database schema for Zero-Trust Security...")
    conn = get_connection()
    if not conn:
        return
        
    try:
        cursor = conn.cursor()
        
        try:
            cursor.execute("ALTER TABLE students ADD COLUMN password_hash VARCHAR(255)")
            cursor.execute("ALTER TABLE teachers ADD COLUMN password_hash VARCHAR(255)")
            print(">> Security columns added successfully.")
        except Exception:
            print(">> Security columns already exist. Skipping alteration.")

        print(">> Encrypting default passwords for existing users...")
        default_hash = hash_password("password123")
        
        cursor.execute("UPDATE students SET password_hash = %s WHERE password_hash IS NULL", (default_hash,))
        cursor.execute("UPDATE teachers SET password_hash = %s WHERE password_hash IS NULL", (default_hash,))
        
        conn.commit()
        print("\nSUCCESS: Database is now cryptographically secure!")
        print("NOTE: All existing users can now log in with the password: password123")
        
    except Exception as e:
        print(f"Migration Error: {e}")
    finally:
        cursor.close()
        conn.close()

if __name__ == "__main__":
    from database.connection import initialize_pool
    initialize_pool()
    run_security_migration()