import sqlite3
import json

DB_PATH = "agri_advisor.db"

def init_db():
    """Initializes the database and creates the table if it doesn't exist."""
    # Using 'with' automatically commits and safely manages the connection
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            query TEXT,
            city TEXT,
            disease TEXT,
            confidence TEXT,
            analysis TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """)

# Run initialization when the file is imported
init_db()


def save_history(query: str, city: str, disease: str, confidence: str, analysis: dict):
    try:
        with sqlite3.connect(DB_PATH) as conn:
            cursor = conn.cursor()
            cursor.execute("""
            INSERT INTO history (
                query,
                city,
                disease,
                confidence,
                analysis
            )
            VALUES (?, ?, ?, ?, ?)
            """, (
                query,
                city,
                disease,
                confidence,
                json.dumps(analysis)
            ))
    except Exception as e:
        print(f"Database Save Error: {e}")


def get_history() -> list:
    try:
        with sqlite3.connect(DB_PATH) as conn:
            cursor = conn.cursor()
            cursor.execute("""
            SELECT
                id,
                query,
                city,
                disease,
                confidence,
                analysis,
                created_at
            FROM history
            ORDER BY id DESC
            """)
            return cursor.fetchall()
    except Exception as e:
        print(f"Database Fetch Error: {e}")
        return []


def clear_history():
    try:
        with sqlite3.connect(DB_PATH) as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM history")
    except Exception as e:
        print(f"Database Clear Error: {e}")