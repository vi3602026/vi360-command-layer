import sqlite3
import os
from datetime import datetime, timezone
from flask import Flask, redirect

app = Flask(__name__)

DB_PATH = os.path.join(os.path.dirname(__file__), "vi360.db")


def get_connection():
    return sqlite3.connect(DB_PATH)


def initialize_scans_table():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS scans (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT,
            client_id TEXT,
            name TEXT,
            email TEXT
        )
    """)

    conn.commit()
    conn.close()


def save_scan(timestamp, source="unknown", name=None, email=None):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO scans (timestamp, client_id, name, email)
        VALUES (?, ?, ?, ?)
    """, (timestamp, source, name, email))

    conn.commit()
    conn.close()


@app.route("/scan/<client_id>")
def scan(client_id):
    timestamp = datetime.now(timezone.utc).isoformat()

    client_redirects = {
        "altin": "https://www.altinbiosciences.com"
    }

    destination = client_redirects.get(client_id, "https://www.google.com")

    save_scan(timestamp, source=client_id)

    return redirect(destination)


def generate_qr(url, filename):
    import qrcode
    img = qrcode.make(url)
    img.save(filename)


if __name__ == "__main__":
    initialize_scans_table()
    print("\nVI360 QR Server starting...")
    print("Scan endpoint: /scan/<client_id>")
    print("Example: /scan/altin\n")
    app.run(host="0.0.0.0", port=5050, debug=False)
