from database.connection import get_connection

def process_fee_payment(student_id, payment_amount):
    """Processes a payment, preventing the student from overpaying."""
    conn = get_connection()
    if not conn:
        return False, "Database connection failed."

    try:
        cursor = conn.cursor()
        
        cursor.execute("SELECT total_fees, fees_paid FROM students WHERE student_id = %s", (student_id,))
        result = cursor.fetchone()
        
        if not result:
            return False, "Student record not found."

        total_fees, fees_paid = result
        total_fees = float(total_fees)
        fees_paid = float(fees_paid)
        balance = total_fees - fees_paid

        if payment_amount <= 0:
            return False, "Payment amount must be greater than zero."
            
        if payment_amount > balance:
            return False, f"Overpayment Error: You cannot pay NGN {payment_amount:,.2f}. Your outstanding balance is only NGN {balance:,.2f}."

        new_paid_total = fees_paid + payment_amount
        cursor.execute("""
            UPDATE students 
            SET fees_paid = %s 
            WHERE student_id = %s
        """, (new_paid_total, student_id))
        
        conn.commit()
        
        new_balance = total_fees - new_paid_total
        return True, f"Payment of NGN {payment_amount:,.2f} successful! New outstanding balance: NGN {new_balance:,.2f}."

    except Exception as e:
        return False, f"Database Error: {e}"
    finally:
        cursor.close()
        conn.close()