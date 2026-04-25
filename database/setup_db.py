import os
from database.connection import get_connection

def build_tables():
    """Reads the schema.sql file and executes it to build the database tables."""
    print("System: Checking database tables...")
    
    conn = get_connection()
    if not conn:
        print("Failed to connect to database. Cannot build tables.")
        return

    cursor = conn.cursor()
    current_dir = os.path.dirname(__file__)
    schema_path = os.path.join(current_dir, 'schema.sql')

    try:
        with open(schema_path, 'r') as file:
            sql_script = file.read()
            
        for statement in sql_script.split(';'):
            if statement.strip():
                cursor.execute(statement)
                
        conn.commit()
        print("System: All database tables verified/created successfully.")
        
    except Exception as e:
        print(f"Error building tables: {e}")
    finally:
        cursor.close()
        conn.close()