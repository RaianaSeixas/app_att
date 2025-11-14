from database.connection import get_connection

def get_next_model_version() -> str:
    """
    Calcula a próxima versão incremental (v1, v2, v3...).
    """
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT model_version FROM models ORDER BY id DESC")
    rows = cur.fetchall()
    conn.close()

    max_n = 0
    for r in rows:
        v = r[0]
        if not v:
            continue
        try:
            n = int(str(v).lstrip("v"))
            if n > max_n:
                max_n = n
        except Exception:
            continue

    return f"v{max_n + 1}"
