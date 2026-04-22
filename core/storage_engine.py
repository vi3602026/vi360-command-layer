import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "..", "vi360.db")


def get_connection():
    return sqlite3.connect(DB_PATH)


def initialize_db():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS emails (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            sender TEXT,
            subject TEXT,
            body TEXT,
            timestamp TEXT,
            is_priority INTEGER,
            is_ignored INTEGER
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS contacts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT UNIQUE,
            contact_type TEXT,
            interaction_count INTEGER,
            last_seen TEXT,
            status TEXT
        )
    """)

    # Migrate existing DB: add status column if it doesn't exist
    try:
        cursor.execute("ALTER TABLE contacts ADD COLUMN status TEXT")
    except Exception:
        pass

    conn.commit()
    conn.close()


def save_email(email_data, filter_data):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO emails (sender, subject, body, timestamp, is_priority, is_ignored)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        email_data["sender"],
        email_data["subject"],
        email_data["body"],
        email_data["timestamp"],
        int(filter_data["is_priority"]),
        int(filter_data["is_ignored"])
    ))

    conn.commit()
    conn.close()


def get_contact(email):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM contacts WHERE email = ?", (email,))
    result = cursor.fetchone()

    conn.close()
    return result


def upsert_contact(email, contact_type, timestamp):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT interaction_count FROM contacts WHERE email = ?", (email,))
    result = cursor.fetchone()

    if result:
        interaction_count = result[0] + 1

        if interaction_count >= 2:
            status = "follow_up"
        else:
            status = "engaged"

        cursor.execute("""
            UPDATE contacts
            SET interaction_count = ?,
                last_seen = ?,
                status = ?
            WHERE email = ?
        """, (interaction_count, timestamp, status, email))

    else:
        cursor.execute("""
            INSERT INTO contacts (email, contact_type, interaction_count, last_seen, status)
            VALUES (?, ?, ?, ?, ?)
        """, (email, contact_type, 1, timestamp, "new"))

    conn.commit()
    conn.close()
