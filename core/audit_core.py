from database.connection import get_connection

def log_action(user_type, user_id, action_taken):
    """Silently records a user's action into the database."""
    conn = get_connection()
    if not conn: return
    
    try:
        cursor = conn.cursor()
        sql = "INSERT INTO audit_logs (user_type, user_id, action_taken) VALUES (%s, %s, %s)"
        cursor.execute(sql, (user_type, user_id, action_taken))
        conn.commit()
    except Exception:
        pass # In a real system, we might log the error to a file, but we don't want to crash the app
    finally:
        cursor.close()
        conn.close()