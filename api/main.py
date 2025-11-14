from fastapi import FastAPI
from api.routes.health import router as health_router
from api.routes.model import router as model_router
from api.routes.retrain import router as retrain_router
from api.routes.predict import router as predict_router
from database.init_db import init_db
from models.model_loader import load_model
from config.config import settings

app = FastAPI(title="Machine Learning API")

# Routers
app.include_router(health_router, prefix="/health", tags=["Health"])
app.include_router(model_router, prefix="/ml", tags=["Model Management"])
app.include_router(retrain_router, prefix="/ml", tags=["Machine Learning"])
app.include_router(predict_router, prefix="/ml", tags=["Machine Learning"])

@app.on_event("startup")
def startup_event():
    # inicializa DB
    init_db()
    # Carrega modelo em memória (opcional — já carrega no predict module também)
    try:
        load_model("sklearn", settings.model_path)
    except Exception:
        # se model.pkl não existir, ignore por enquanto
        pass
