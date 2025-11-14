import sqlite3
import os

DB_PATH = os.getenv("DB_PATH", "database/ml_api.db")

def get_connection():
    """
    Retorna uma conexão SQLite configurada para retornar dict-like rows.
    """
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn
