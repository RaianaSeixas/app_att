import joblib
import os
from typing import Any
from config.config import settings
from database.model_repo import get_active_model

# Cache global simples para evitar recarregamentos desnecessários
_cached = {"path": None, "model": None}


def _load_sklearn(path: str) -> Any:
    return joblib.load(path)


def _load_tensorflow(path: str) -> Any:
    import tensorflow as tf
    return tf.keras.models.load_model(path)


def load_model(model_type: str = "sklearn", model_path: str = None, use_cache: bool = True):
    """
    Carrega o modelo ativo (ou um caminho específico) de forma agnóstica.
    - model_type: 'sklearn' | 'tensorflow'
    - model_path: caminho customizado
    - use_cache: evita recarregar se for o mesmo arquivo
    """
    global _cached
    active = get_active_model()
    path = model_path or (active["model_path"] if active else settings.model_path)

    if use_cache and _cached["model"] is not None and _cached["path"] == path:
        return _cached["model"]

    if not os.path.exists(path):
        raise FileNotFoundError(f"Model file not found: {path}")

    if model_type == "sklearn":
        model = _load_sklearn(path)
    elif model_type == "tensorflow":
        model = _load_tensorflow(path)
    else:
        # autodetecta tipo pela extensão
        if path.endswith((".pkl", ".joblib")):
            model = _load_sklearn(path)
        else:
            model = _load_tensorflow(path)

    _cached["model"] = model
    _cached["path"] = path
    return model


def clear_cache():
    """Limpa o cache de modelo carregado."""
    global _cached
    _cached = {"path": None, "model": None}


def reload_model():
    """Força recarregamento do modelo ativo."""
    clear_cache()
    return load_model()
