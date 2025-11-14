from pydantic import BaseModel, Field
from typing import Optional, List


class PredictionInput(BaseModel):
    Pclass: int
    Sex: int
    Age: float
    SibSp: int
    Parch: int
    Fare: float
    Embarked: int


class PredictionOutput(BaseModel):
    prediction_id: str
    prediction: int
    correct: Optional[bool] = None


class PredictRequest(BaseModel):
    data: List[PredictionInput] = Field(..., description="Lista de registros para predizer")


class PredictResponse(BaseModel):
    call_id: str
    created_at: str
    model: Optional[dict] = None
    predictions: List[PredictionOutput]
    metrics: Optional[dict] = None


class ModelSwitchRequest(BaseModel):
    model_name: str = Field(..., description="Nome do modelo (ex: random_forest)")
    model_version: str = Field(..., description="Versão do modelo (ex: v2)")
    model_path: str = Field(..., description="Caminho para o arquivo do modelo (p.ex. models/model_v2.pkl)")
    model_type: str = Field("sklearn", description="Tipo de modelo: 'sklearn' ou 'tensorflow' (default: sklearn)")


class ModelInfo(BaseModel):
    id: Optional[int]
    model_name: str
    model_version: str
    model_path: str
    registered_at: Optional[str]


class RetrainRequest(BaseModel):
    reason: Optional[str] = Field("manual_trigger", description="Motivo do retreinamento")
