from database.connection import get_connection

def create_audit_table():
    print("System: Initializing the Invisible Audit Trail...")
    conn = get_connection()
    if not conn: return
        
    try:
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS audit_logs (
                log_id INT AUTO_INCREMENT PRIMARY KEY,
                user_type VARCHAR(50) NOT NULL,
                user_id INT NOT NULL,
                action_taken VARCHAR(255) NOT NULL,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        conn.commit()
        print("SUCCESS: Audit table created and ready for tracking.")
    except Exception as e:
        print(f"Migration Error: {e}")
    finally:
        cursor.close()
        conn.close()

if __name__ == "__main__":
    from database.connection import initialize_pool
    initialize_pool()
    create_audit_table()