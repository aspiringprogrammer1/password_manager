import sqlite3
import os

class DatabaseManager:
    def __init__(self, db_name="data/vault.db"):
        self.db_name = db_name
        self.init_db()

    def init_db(self):
        """Initialize the database tables."""
        os.makedirs(os.path.dirname(self.db_name), exist_ok=True)
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        # Table for storing credentials
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS credentials (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                site_name TEXT NOT NULL,
                username TEXT NOT NULL,
                encrypted_password TEXT NOT NULL,
                category TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Table for Master Password Hash (Simple verification)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS master (
                id INTEGER PRIMARY KEY,
                password_hash TEXT NOT NULL
            )
        ''')
        conn.commit()
        conn.close()

    def add_entry(self, site, username, enc_password, category="General"):
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        cursor.execute("INSERT INTO credentials (site_name, username, encrypted_password, category) VALUES (?, ?, ?, ?)",
                       (site, username, enc_password, category))
        conn.commit()
        conn.close()

    def get_entries(self):
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM credentials")
        rows = cursor.fetchall()
        conn.close()
        return rows

    def delete_entry(self, entry_id):
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        cursor.execute("DELETE FROM credentials WHERE id = ?", (entry_id,))
        conn.commit()
        conn.close()

    def set_master_hash(self, hash_val):
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        cursor.execute("DELETE FROM master") # Ensure only one exists
        cursor.execute("INSERT INTO master (password_hash) VALUES (?)", (hash_val,))
        conn.commit()
        conn.close()

    def get_master_hash(self):
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        cursor.execute("SELECT password_hash FROM master")
        data = cursor.fetchone()
        conn.close()
        return data[0] if data else None