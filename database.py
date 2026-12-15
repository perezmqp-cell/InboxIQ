# ====================================
# INBOXIQ - DATABASE MODULE
# ====================================

import sqlite3

DATABASE_NAME = "inboxiq.db"


def get_connection():

    return sqlite3.connect(DATABASE_NAME)

def initialize_database():

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS emails (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            sender TEXT NOT NULL,
            subject TEXT NOT NULL,
            category TEXT NOT NULL,
            priority TEXT NOT NULL,
            summary TEXT NOT NULL,
            suggested_response TEXT NOT NULL,
            action TEXT NOT NULL,
            review_status TEXT DEFAULT 'Pending Review',
            final_response TEXT DEFAULT '',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)

        # Check existing database columns

    cursor.execute("PRAGMA table_info(emails)")

    columns = [
        column[1] for column in cursor.fetchall()
    ]

    if "gmail_message_id" not in columns:

        cursor.execute("""
            ALTER TABLE emails
            ADD COLUMN gmail_message_id TEXT
        """)

    cursor.execute("""
        CREATE UNIQUE INDEX IF NOT EXISTS
        idx_gmail_message_id
        ON emails(gmail_message_id)
    """)

    # ====================================
    # EMAIL DELIVERY TRACKING
    # ====================================

    if "send_status" not in columns:

        cursor.execute("""
            ALTER TABLE emails
            ADD COLUMN send_status TEXT
            NOT NULL DEFAULT 'Not Sent'
        """)

    if "sent_at" not in columns:

        cursor.execute("""
            ALTER TABLE emails
            ADD COLUMN sent_at TEXT
        """)

    if "sent_message_id" not in columns:

        cursor.execute("""
            ALTER TABLE emails
            ADD COLUMN sent_message_id TEXT
        """)

    connection.commit()

    connection.close()

# ====================================
# CREATE EMAIL RECORD
# ====================================

def save_email(record):

    connection = get_connection()

    try:

        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO emails (
                sender,
                subject,
                category,
                priority,
                summary,
                suggested_response,
                action,
                review_status,
                final_response,
                gmail_message_id
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            record["sender"],
            record["subject"],
            record["category"],
            record["priority"],
            record["summary"],
            record["suggested_response"],
            record["action"],
            record["review_status"],
            record["final_response"],
            record.get("gmail_message_id")
        ))

        email_id = cursor.lastrowid

        connection.commit()

        return email_id

    except Exception:

        connection.rollback()

        raise

    finally:

        connection.close()

# ====================================
# READ EMAIL RECORDS
# ====================================

def get_emails():

    connection = get_connection()

    connection.row_factory = sqlite3.Row

    cursor = connection.cursor()

    cursor.execute("""
        SELECT *
        FROM emails
        ORDER BY id ASC
    """)

    rows = cursor.fetchall()

    records = []

    for row in rows:

        records.append(dict(row))

    connection.close()

    return records

# ====================================
# UPDATE REVIEW STATUS
# ====================================

def update_review(email_id, status, final_response):

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute("""
        UPDATE emails
        SET review_status = ?,
            final_response = ?
        WHERE id = ?
    """, (
        status,
        final_response,
        email_id
    ))

    connection.commit()

    connection.close()


# ====================================
# DUPLICATE EMAIL DETECTION
# ====================================

def email_exists(message_id):

    connection = get_connection()

    try:

        cursor = connection.cursor()

        cursor.execute("""
            SELECT id
            FROM emails
            WHERE gmail_message_id = ?
        """, (message_id,))

        result = cursor.fetchone()

        return result is not None

    finally:

        connection.close()

# ====================================
# EMAIL SENDING PROTECTION
# ====================================

def reserve_email_for_sending(email_id):

    connection = get_connection()

    try:

        cursor = connection.cursor()

        cursor.execute("""
            UPDATE emails
            SET send_status = 'Sending'
            WHERE id = ?
            AND review_status = 'Approved'
            AND send_status = 'Not Sent'
            AND gmail_message_id IS NOT NULL
            AND TRIM(final_response) != ''
        """, (email_id,))

        reserved = cursor.rowcount == 1

        connection.commit()

        return reserved

    finally:

        connection.close()

# ====================================
# SUCCESSFUL EMAIL DELIVERY
# ====================================

def mark_email_sent(email_id, sent_message_id):

    connection = get_connection()

    try:

        cursor = connection.cursor()

        cursor.execute("""
            UPDATE emails
            SET send_status = 'Sent',
                sent_at = CURRENT_TIMESTAMP,
                sent_message_id = ?
            WHERE id = ?
            AND send_status = 'Sending'
        """, (sent_message_id, email_id))

        connection.commit()

        return cursor.rowcount == 1

    finally:

        connection.close()

# ====================================
# UNCERTAIN EMAIL DELIVERY
# ====================================

def mark_send_uncertain(email_id):

    connection = get_connection()

    try:

        cursor = connection.cursor()

        cursor.execute("""
            UPDATE emails
            SET send_status = 'Needs Verification'
            WHERE id = ?
            AND send_status = 'Sending'
        """, (email_id,))

        connection.commit()

    finally:

        connection.close()