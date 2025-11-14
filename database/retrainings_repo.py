from database.connection import get_connection

def list_retrainings(limit: int = 100, offset: int = 0):
    """Lista todos os retreinamentos."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT 
            id,
            call_id,
            model_id,
            model_name,
            model_version,
            model_type,
            status,
            created_at
        FROM retrainings
        ORDER BY created_at DESC
        LIMIT ? OFFSET ?
    """, (limit, offset))
    rows = [dict(r) for r in cur.fetchall()]
    conn.close()
    return rows


def get_retraining_by_call(call_id: str):
    """Retorna um retreinamento específico."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT 
            id,
            call_id,
            model_id,
            model_name,
            model_version,
            model_type,
            status,
            created_at
        FROM retrainings
        WHERE call_id = ?
    """, (call_id,))
    row = cur.fetchone()
    conn.close()
    return dict(row) if row else None
