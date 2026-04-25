import bcrypt
from database.connection import get_connection 

def hash_password(plain_text_password):
    """Encrypts a password using bcrypt and dynamic salting."""
    password_bytes = plain_text_password.encode('utf-8')
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(password_bytes, salt)
    return hashed.decode('utf-8')

def verify_password(plain_text_password, hashed_password):
    """Checks if a typed password matches the encrypted database hash."""
    password_bytes = plain_text_password.encode('utf-8')
    hashed_bytes = hashed_password.encode('utf-8')
    return bcrypt.checkpw(password_bytes, hashed_bytes)

# --- NEW FUNCTION BELOW ---
def update_user_password(table_name, user_id, new_plain_password):
    """Securely hashes a new password and saves it to the specified database table."""
    conn = get_connection()
    if not conn:
        return False, "Database connection failed."

    try:
        new_hashed_password = hash_password(new_plain_password)
        cursor = conn.cursor()
        

        id_column = "student_id" if table_name == "students" else "teacher_id"
        
        sql = f"UPDATE {table_name} SET password_hash = %s WHERE {id_column} = %s"
        cursor.execute(sql, (new_hashed_password, user_id))
        conn.commit()
        
        if cursor.rowcount == 0:
            return False, "User not found."
            
        return True, "Password updated successfully!"
        
    except Exception as e:
        return False, f"Database Error: {e}"
    finally:
        cursor.close()
        conn.close()