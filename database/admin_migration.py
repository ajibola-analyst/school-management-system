from database.connection import get_connection
from core.security_core import hash_password

def secure_admin_panel():
    print("System: Securing the Admin Gateway...")
    conn = get_connection()
    if not conn: 
        return
        
    try:
        cursor = conn.cursor()
        

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS admins (
                admin_id INT AUTO_INCREMENT PRIMARY KEY,
                username VARCHAR(50) UNIQUE NOT NULL,
                password_hash VARCHAR(255) NOT NULL
            )
        """)


        cursor.execute("SELECT COUNT(*) FROM admins WHERE username = 'master_admin'")
        if cursor.fetchone()[0] == 0:

            print(">> Generating cryptographic keys for Master Admin...")
            hashed_pw = hash_password("Admin@2026")
            cursor.execute("INSERT INTO admins (username, password_hash) VALUES (%s, %s)", ("master_admin", hashed_pw))
            conn.commit()
            print("\nSUCCESS: Admin vault locked down!")
            print(">> Your Master Username is: master_admin")
            print(">> Your Master Password is: Admin@2026")
        else:
            print("\n>> Admin vault is already secured.")

    except Exception as e:
        print(f"Migration Error: {e}")
    finally:
        cursor.close()
        conn.close()

if __name__ == "__main__":
    from database.connection import initialize_pool
    initialize_pool()
    secure_admin_panel()