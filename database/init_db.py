from database.connection import get_connection

def init_db():
    conn = get_connection()
    cur = conn.cursor()

    # predictions
    cur.execute("""
    CREATE TABLE IF NOT EXISTS predictions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        prediction_id TEXT UNIQUE,
        call_id TEXT,
        model_id TEXT,
        input_data TEXT,
        prediction TEXT,
        correct INTEGER,
        created_at TEXT
    )
    """)

    # metrics
    cur.execute("""
    CREATE TABLE IF NOT EXISTS metrics (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        call_id TEXT,
        accuracy REAL,
        precision REAL,
        recall REAL,
        f1 REAL,
        created_at TEXT
    )
    """)

    # retrainings
    cur.execute("""
    CREATE TABLE IF NOT EXISTS retrainings (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        call_id TEXT,
        model_id TEXT,
        model_name TEXT,
        model_version TEXT,
        model_type TEXT,
        status TEXT,
        created_at TEXT
    )
    """)

    # models
    cur.execute("""
    CREATE TABLE IF NOT EXISTS models (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        model_id TEXT,
        model_name TEXT NOT NULL,
        model_version TEXT NOT NULL,
        model_type TEXT NOT NULL,
        model_path TEXT NOT NULL,
        registered_at TEXT NOT NULL,
        is_active INTEGER DEFAULT 0
    )
    """)

    conn.commit()
    conn.close()
    print("💾 Banco inicializado com sucesso.")
