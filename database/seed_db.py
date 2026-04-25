import random
from datetime import datetime, timedelta
from database.connection import get_connection


FIRST_NAMES = [
    "Adebayo", "Olamide", "Ayomide", "Folashade", "Temitope", 
    "Oluwaseun", "Abiola", "Bukola", "Damilola", "Babajide", 
    "Funke", "Gbenga", "Idowu", "Jumoke", "Kehinde", 
    "Lanre", "Mojisola", "Opeyemi", "Pelumi", "Yetunde"
]

LAST_NAMES = [
    "Adeyemi", "Balogun", "Fashola", "Durojaiye", "Egbeyemi", 
    "Falola", "Gbadamosi", "Ilori", "Jegede", "Kolawole", 
    "Lawal", "Makinde", "Ojo", "Popoola", "Quadri", 
    "Raji", "Salako", "Ogunleye", "Bankole", "Yekini"
]


COURSE_BANK = {
    "Chemistry": [
        ("What is the standard molar volume of an ideal gas at STP?", "22.4 L", "24.0 L", "100 L", "A"),
        ("Which element has the chemical symbol 'Fe'?", "Fluorine", "Iron", "Francium", "B"),
        ("What is the pH level of pure water?", "7", "0", "14", "A")
    ],
    "Data Analysis": [
        ("Which Python library is used for data manipulation?", "Pandas", "Flask", "Django", "A"),
        ("What does SQL stand for?", "Simple Query Logic", "Structured Query Language", "Standard Question List", "B")
    ],
    "Mathematics": [
        ("What is the derivative of 2x^2?", "4x", "2x", "x^2", "A"),
        ("What is the square root of 144?", "10", "12", "14", "B")
    ],
    "Biology": [
        ("What is the powerhouse of the cell?", "Nucleus", "Ribosome", "Mitochondria", "C"),
        ("How many chromosomes are in a human somatic cell?", "23", "46", "44", "B")
    ],
    "English Language": [
        ("Which is a synonym for 'rapid'?", "Slow", "Quick", "Stagnant", "B"),
        ("Identify the verb: 'The cat slept soundly.'", "Cat", "Slept", "Soundly", "B")
    ]
}

def random_date(start_days_ago, end_days_ago):
    """Generates a random datetime between two past ranges."""
    delta = random.randint(end_days_ago, start_days_ago)
    return datetime.now() - timedelta(days=delta)

def seed_database():
    conn = get_connection()
    if not conn:
        print("Failed to connect to the database.")
        return

    try:
        cursor = conn.cursor()

        print("System: Wiping old data for a fresh start...")
        cursor.execute("SET FOREIGN_KEY_CHECKS = 0")
        cursor.execute("TRUNCATE TABLE results")
        cursor.execute("TRUNCATE TABLE questions")
        cursor.execute("TRUNCATE TABLE courses")
        cursor.execute("TRUNCATE TABLE students")
        cursor.execute("TRUNCATE TABLE teachers")
        cursor.execute("SET FOREIGN_KEY_CHECKS = 1")

   
        print("System: Generating 10 dynamic Nigerian Teachers...")
        teacher_data = []
        for _ in range(10):
            fname = random.choice(FIRST_NAMES)
            lname = random.choice(LAST_NAMES)
            salary = round(random.uniform(150000.00, 450000.00), 2)
            hire_date = random_date(1500, 30)
            teacher_data.append((fname, lname, salary, hire_date))

        cursor.executemany("INSERT INTO teachers (first_name, last_name, salary, hire_date) VALUES (%s, %s, %s, %s)", teacher_data)
        

        cursor.execute("SELECT teacher_id FROM teachers")
        teacher_ids = [row[0] for row in cursor.fetchall()]

       
        print("System: Generating 15 dynamic Nigerian Students...")
        student_data = []
        for _ in range(15):
            fname = random.choice(FIRST_NAMES)
            lname = random.choice(LAST_NAMES)
            total_fees = float(random.choice([150000, 200000, 250000]))
            fees_paid = float(random.choice([0, total_fees * 0.5, total_fees]))
            enrollment_date = random_date(800, 10)
            student_data.append((fname, lname, total_fees, fees_paid, enrollment_date))

        cursor.executemany("INSERT INTO students (first_name, last_name, total_fees, fees_paid, enrollment_date) VALUES (%s, %s, %s, %s, %s)", student_data)
        

        cursor.execute("SELECT student_id FROM students")
        student_ids = [row[0] for row in cursor.fetchall()]


        print("System: Linking Courses to Teachers...")
        course_data = []
        course_names = list(COURSE_BANK.keys())
        
        for course_name in course_names:

            assigned_teacher = random.choice(teacher_ids)
            course_data.append((course_name, assigned_teacher))
            
        cursor.executemany("INSERT INTO courses (course_name, teacher_id) VALUES (%s, %s)", course_data)
        
        cursor.execute("SELECT course_id, course_name FROM courses")
        course_records = cursor.fetchall()


        print("System: Populating Examination Questions...")
        question_data = []
        for course_id, course_name in course_records:
            questions = COURSE_BANK.get(course_name, [])
            for q_text, opt_a, opt_b, opt_c, correct in questions:
                question_data.append((course_id, q_text, opt_a, opt_b, opt_c, correct))
                
        cursor.executemany("INSERT INTO questions (course_id, question_text, option_a, option_b, option_c, correct_option) VALUES (%s, %s, %s, %s, %s, %s)", question_data)


        print("System: Simulating Academic Results...")
        result_data = []
        for student in student_ids:
            courses_taken = random.sample([c[0] for c in course_records], random.randint(2, 4))
            for course_id in courses_taken:
                score = random.randint(40, 100) 
                test_date = random_date(100, 1) 
                result_data.append((student, course_id, score, test_date))
                
        cursor.executemany("INSERT INTO results (student_id, course_id, score, test_date) VALUES (%s, %s, %s, %s)", result_data)

        conn.commit()
        print("\n" + "="*50)
        print("DATABASE SEEDING COMPLETE!")
        print(f"-> {len(teacher_data)} Teachers inserted.")
        print(f"-> {len(student_data)} Students inserted.")
        print(f"-> {len(course_data)} Courses linked.")
        print(f"-> {len(question_data)} Questions generated.")
        print(f"-> {len(result_data)} Test Results recorded.")
        print("="*50)

    except Exception as e:
        print(f"Database Error while seeding: {e}")
    finally:
        cursor.close()
        conn.close()

if __name__ == "__main__":
    from database.connection import initialize_pool
    initialize_pool()
    seed_database()