"""
Repositório para interagir com a tabela `predictions`.

Melhorias:
- Serializa/parseia JSON de input_data ao retornar.
- Função de inserção em batch com transação.
- Paginação e ordenação consistentes.
- delete_prediction retorna boolean.
"""
import json
from datetime import datetime
from typing import Optional, List
from database.connection import get_connection

def insert_prediction_record(prediction_id: str,
                             call_id: str,
                             input_data: dict,
                             prediction: int,
                             correct: Optional[int],
                             model_name: Optional[str] = None,
                             model_version: Optional[str] = None):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        INSERT INTO predictions
          (prediction_id, call_id, input_data, prediction, correct, model_name, model_version, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            prediction_id,
            call_id,
            json.dumps(input_data, ensure_ascii=False),
            json.dumps(prediction),
            correct if correct is not None else None,
            model_name,
            model_version,
            datetime.utcnow().isoformat()
        )
    )
    conn.commit()
    conn.close()

def insert_prediction_batch(records: List[tuple]):
    """
    Insere múltiplos registros dentro de uma mesma transação.
    Cada record: (prediction_id, call_id, input_data(dict), prediction, correct, model_id, created_at)
    """
    conn = get_connection()
    cursor = conn.cursor()
    try:
        payloads = []
        now = datetime.utcnow().isoformat()
        for r in records:
            payloads.append((
                r[0],  # prediction_id
                r[1],  # call_id
                r[2],  # model_id
                json.dumps(r[3], ensure_ascii=False),  # input_data
                json.dumps(r[4]),  # prediction (padrão serializado)
                r[5] if r[5] is not None else None,  # correct
                now
            ))
        cursor.executemany(
            """
            INSERT INTO predictions
              (prediction_id, call_id, model_id, input_data, prediction, correct, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            payloads
        )
        conn.commit()
    finally:
        conn.close()

def list_predictions(limit: int = 100, offset: int = 0) -> List[dict]:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT * FROM predictions ORDER BY created_at DESC LIMIT ? OFFSET ?",
        (limit, offset)
    )
    rows = cursor.fetchall()
    conn.close()
    results = []
    for r in rows:
        item = dict(r)
        try:
            item["input_data"] = json.loads(item["input_data"]) if item.get("input_data") else None
        except Exception:
            item["input_data"] = item.get("input_data")
        try:
            item["prediction"] = json.loads(item["prediction"]) if item.get("prediction") else None
        except Exception:
            pass
        results.append(item)
    return results

def get_prediction(prediction_id: str) -> Optional[dict]:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM predictions WHERE prediction_id = ?", (prediction_id,))
    row = cursor.fetchone()
    conn.close()
    if not row:
        return None
    result = dict(row)
    # desserializa input_data e prediction quando possível
    try:
        result["input_data"] = json.loads(result["input_data"]) if result.get("input_data") else None
    except Exception:
        result["input_data"] = result.get("input_data")
    try:
        result["prediction"] = json.loads(result["prediction"]) if result.get("prediction") else None
    except Exception:
        pass
    return result

def get_predictions_by_call(call_id: str) -> Optional[dict]:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM predictions WHERE call_id = ?", (call_id,))
    rows = cursor.fetchall()
    conn.close()
    results = []
    
    if not rows:
        return None

    for r in rows:
        item = dict(r)
        try:
            item["input_data"] = json.loads(item["input_data"]) if item.get("input_data") else None
        except Exception:
            item["input_data"] = item.get("input_data")
        try:
            item["prediction"] = json.loads(item["prediction"]) if item.get("prediction") else None
        except Exception:
            pass
        results.append(item)
    return results

def delete_prediction(prediction_id: str) -> bool:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM predictions WHERE prediction_id = ?", (prediction_id,))
    conn.commit()
    changed = cursor.rowcount
    conn.close()
    return changed > 0

def delete_predictions_by_call(call_id: str) -> bool:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM predictions WHERE call_id = ?", (call_id,))
    conn.commit()
    changed = cursor.rowcount
    conn.close()
    return changed > 0