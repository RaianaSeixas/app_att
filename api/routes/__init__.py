from .health import router as health_router
from .model import router as model_router
from .predict import router as predict_router

__all__ = [
    "health_router",
    "model_router",
    "predict_router",
]
