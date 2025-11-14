"""
Repositório para a tabela `metrics`.
- Insere métricas por call_id
- Retorna listas paginadas
- Busca por call_id
"""
from datetime import datetime
from typing import List
from database.connection import get_connection

def insert_metrics(call_id: str, metrics: dict):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        INSERT INTO metrics (call_id, accuracy, precision, recall, f1, created_at)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (
            call_id,
            metrics.get("accuracy"),
            metrics.get("precision"),
            metrics.get("recall"),
            metrics.get("f1"),
            datetime.utcnow().isoformat()
        )
    )
    conn.commit()
    conn.close()

def list_metrics(limit: int = 100, offset: int = 0) -> List[dict]:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM metrics ORDER BY created_at DESC LIMIT ? OFFSET ?", (limit, offset))
    rows = cursor.fetchall()
    conn.close()
    return [dict(r) for r in rows]

def get_metrics_by_call(call_id: str) -> List[dict]:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM metrics WHERE call_id = ? ORDER BY created_at DESC", (call_id,))
    rows = cursor.fetchall()
    conn.close()
    return [dict(r) for r in rows]

def delete_metrics_by_call(call_id: str) -> bool:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM metrics WHERE call_id = ?", (call_id,))
    conn.commit()
    changed = cursor.rowcount
    conn.close()
    return changed > 0
