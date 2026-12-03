import mysql.connector

import config
from errors import ApiError


def get_connection():
    return mysql.connector.connect(**config.DB_CONFIG)


def _fetch_one(sql, params):
    conn = get_connection()
    try:
        cur = conn.cursor(dictionary=True)
        cur.execute(sql, params)
        return cur.fetchone()
    finally:
        conn.close()


# ---- insurance_plans -------------------------------------------------------
def fetch_plan(plan_code):
    return _fetch_one(
        "SELECT plan_code, plan_name, coverage_percent, max_coverage "
        "FROM insurance_plans WHERE plan_code = %s",
        (plan_code,),
    )


# ---- invoices --------------------------------------------------------------
def fetch_invoice(appointment_id):
    return _fetch_one("SELECT * FROM invoices WHERE appointment_id = %s", (appointment_id,))


def insert_invoice(appointment_id, patient_id, price):
    conn = get_connection()
    try:
        cur = conn.cursor(dictionary=True)
        try:
            cur.execute(
                "INSERT INTO invoices (appointment_id, patient_id, consultation_fee, loyalty_discount, "
                "insurance_covered, booking_fee, total) VALUES (%s, %s, %s, %s, %s, %s, %s)",
                (
                    appointment_id,
                    patient_id,
                    price["consultation_fee"],
                    price["loyalty_discount"],
                    price["insurance_covered"],
                    price["booking_fee"],
                    price["total"],
                ),
            )
            conn.commit()
        except mysql.connector.IntegrityError:
            raise ApiError(409, "INVOICE_EXISTS", f"Appointment {appointment_id} already has an invoice")
        cur.execute("SELECT * FROM invoices WHERE invoice_id = %s", (cur.lastrowid,))
        return cur.fetchone()
    finally:
        conn.close()


def mark_invoice_cancelled(appointment_id):
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            "UPDATE invoices SET status = 'CANCELLED' WHERE appointment_id = %s AND status = 'ISSUED'",
            (appointment_id,),
        )
        conn.commit()
        return cur.rowcount
    finally:
        conn.close()
