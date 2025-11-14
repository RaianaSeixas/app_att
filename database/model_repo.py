import uuid
from datetime import datetime
from database.connection import get_connection

def register_model(model_name: str, model_version: str, model_path: str, model_type: str) -> str:
    """
    Registra um novo modelo (sem alterar ativo).
    Retorna o ID do registro criado.
    """
    conn = get_connection()
    cur = conn.cursor()

    model_id = str(uuid.uuid4())
    cur.execute(
        """
        INSERT INTO models (model_id, model_name, model_version, model_path, model_type, registered_at, is_active)
        VALUES (?, ?, ?, ?, ?, ?, 0)
        """,
        (model_id, model_name, model_version, model_path, model_type, datetime.utcnow().isoformat())
    )

    conn.commit()
    new_id = cur.lastrowid
    conn.close()
    return new_id


def list_existing_models():
    """
    Retorna apenas os modelos únicos
    Considera o registro mais recente de cada model_id.
    """
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT m.*
        FROM models m
        INNER JOIN (
            SELECT model_id, MAX(registered_at) AS max_date
            FROM models
            GROUP BY model_id
        ) latest
        ON m.model_id = latest.model_id AND m.registered_at = latest.max_date
        ORDER BY m.registered_at DESC
    """)
    rows = [dict(r) for r in cur.fetchall()]
    conn.close()
    return rows


def get_active_model():
    """Retorna o modelo ativo atual."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM models WHERE is_active = 1 ORDER BY id DESC LIMIT 1")
    row = cur.fetchone()
    conn.close()
    return dict(row) if row else None


def switch_active_model(model_id: int):
    """Ativa um modelo específico e desativa o anterior."""
    conn = get_connection()
    cur = conn.cursor()

    # verifica se o modelo existe
    cur.execute("SELECT * FROM models WHERE id = ?", (model_id,))
    target = cur.fetchone()
    if not target:
        conn.close()
        return False

    # desativa todos e ativa o desejado
    cur.execute("UPDATE models SET is_active = 0")
    cur.execute("UPDATE models SET is_active = 1 WHERE id = ?", (model_id,))
    conn.commit()
    conn.close()
    return True


def set_active_model(model_name: str, model_version: str, model_path: str, model_type: str = "sklearn") -> int:
    """
    Registra um novo modelo e o define como ativo.
    """
    conn = get_connection()
    cur = conn.cursor()

    # desativa todos
    cur.execute("UPDATE models SET is_active = 0")

    model_id = str(uuid.uuid4())
    cur.execute(
        """
        INSERT INTO models (model_id, model_name, model_version, model_path, model_type, registered_at, is_active)
        VALUES (?, ?, ?, ?, ?, ?, 1)
        """,
        (model_id, model_name, model_version, model_path, model_type, datetime.utcnow().isoformat())
    )

    conn.commit()
    new_id = cur.lastrowid
    conn.close()
    return new_id

def get_model_by_version(version: str):
    """
    Busca um modelo específico pela versão.
    """
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM models WHERE model_version = ? ORDER BY id DESC", (version,))
    rows = [dict(r) for r in cur.fetchall()]
    conn.close()
    return rows