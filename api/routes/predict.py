import pandas as pd
import numpy as np
import uuid
from datetime import datetime
from fastapi import APIRouter, HTTPException, Query
from models.schemas import PredictionInput
from config.config import settings
from models.model_loader import load_model
from database.model_repo import get_active_model
from database.predictions_repo import (
    insert_prediction_batch,
    get_prediction,
    get_predictions_by_call,
    list_predictions,
    delete_prediction,
    delete_predictions_by_call,
)
from database.metrics_repo import (
    insert_metrics,
    list_metrics,
    get_metrics_by_call,
    delete_metrics_by_call,
)
from metrics.calculator import calculate_metrics
import joblib
import logging

router = APIRouter()

logger = logging.getLogger(__name__)


# ------------------------
# Realizar predição
# ------------------------
@router.post("/predict")
def make_prediction(data: list[PredictionInput]):
    """
    Realiza predições em batch:
    - Gera um call_id único
    - Calcula métricas caso haja ground-truth disponível
    - Armazena tudo no banco (predições + métricas)
    """
    try:
        call_id = str(uuid.uuid4())
        model_info = get_active_model()
        model_type = model_info.get("model_type", "sklearn")
        model = load_model(model_type=model_type, model_path=model_info["model_path"])

        df = pd.DataFrame([d.model_dump() for d in data])
        preds = np.ravel(model.predict(df)).tolist()

        # Carregar dados de referência (se disponíveis)
        try:
            X_test = pd.read_json(settings.x_test_path)
            y_test = joblib.load(settings.y_test_path)
        except Exception:
            X_test, y_test = None, None

        batch_records, responses, y_true_list, y_pred_list = [], [], [], []

        # Criar hash único por linha para X_test e df
        def row_hash(row):
            # Usa tupla dos valores como base (convertendo para tipos simples)
            return hash(tuple(map(str, row.values)))

        # Garante a mesma ordem de colunas entre df e X_test
        X_test = X_test[df.columns]

        # Calcula hashes de X_test e cria um mapa hash -> y_true
        X_test_hash = X_test.apply(row_hash, axis=1)
        hash_map = dict(zip(X_test_hash, y_test))

        # Calcula os hashes do df
        df_hash = df.apply(row_hash, axis=1)

        batch_records, responses, y_true_list, y_pred_list = [], [], [], []

        for i, row in df.iterrows():
            prediction_id = str(uuid.uuid4())
            pred_value = int(preds[i])
            correct = None
            y_true = None

            # Verifica se o hash da linha existe no conjunto de teste
            h = df_hash[i]
            if h in hash_map:
                y_true = int(hash_map[h])
                correct = int(y_true == pred_value)
                y_true_list.append(y_true)
                y_pred_list.append(pred_value)

            batch_records.append(
                (
                    prediction_id,
                    call_id,
                    model_info["model_id"],
                    row.to_dict(),
                    pred_value,
                    correct,
                )
            )

            responses.append(
                {
                    "prediction_id": prediction_id,
                    "prediction": pred_value,
                    "correct": bool(correct) if correct is not None else None,
                }
            )

        insert_prediction_batch(batch_records)

        metrics = None
        if y_true_list:
            metrics = calculate_metrics(y_true_list, y_pred_list)
            insert_metrics(call_id, metrics)

        return {
            "call_id": call_id,
            "created_at": datetime.utcnow().isoformat(),
            "model": model_info,
            "predictions": responses,
            "metrics": metrics,
        }

    except Exception as e:
        logger.exception("Prediction failed")
        raise HTTPException(status_code=500, detail=f"Prediction failed: {e}")


# ------------------------
# Listar predições
# ------------------------
@router.get("/predictions")
def api_list_predictions(limit: int = Query(100, le=1000), offset: int = 0):
    """
    Lista todas as predições.
    """
    return list_predictions(limit=limit, offset=offset)


@router.get("/predictions/by_id/{prediction_id}")
def api_get_prediction(prediction_id: str):
    """
    Lista uma predição específica por prediction_id.
    """
    p = get_prediction(prediction_id)
    if not p:
        raise HTTPException(status_code=404, detail="Prediction not found")
    return p


@router.get("/predictions/by_call/{call_id}")
def api_get_predictions_by_call(call_id: str):
    """
    Lista predições específicas por call_id.
    """
    p = get_predictions_by_call(call_id)
    if not p:
        raise HTTPException(status_code=404, detail="Call not found")
    return p


# ------------------------
# Deletar predição
# ------------------------
@router.delete("/predictions/by_id/{prediction_id}")
def api_delete_prediction(prediction_id: str):
    """
    Deleta predição específica por prediction_id.
    """
    deleted = delete_prediction(prediction_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Prediction not found")
    return {"deleted": True, "prediction_id": prediction_id}


@router.delete("/predictions/by_call/{call_id}")
def api_delete_predictions_by_call(call_id: str):
    """
    Deleta predições específicas por call_id.
    """
    deleted = delete_predictions_by_call(call_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Call not found")
    return {"deleted": True, "call_id": call_id}


# ------------------------
# Métricas
# ------------------------
@router.get("/metrics")
def api_list_metrics(limit: int = Query(100, le=1000), offset: int = 0):
    """
    Lista todas as métricas obtidas.
    """
    return list_metrics(limit=limit, offset=offset)


@router.get("/metrics/by_call/{call_id}")
def api_get_metrics_by_call(call_id: str):
    """
    Lista métricas esepcíficas por call_id.
    """
    rows = get_metrics_by_call(call_id)
    if not rows:
        raise HTTPException(status_code=404, detail="No metrics found for call_id")
    return rows


@router.delete("/metrics/by_call/{call_id}")
def api_delete_metrics_by_call(call_id: str):
    """
    Deleta métricas esepcíficas por call_id.
    """
    deleted = delete_metrics_by_call(call_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Metric not found")
    return {"deleted": True, "call_id": call_id}
