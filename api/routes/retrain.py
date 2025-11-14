from fastapi import APIRouter, HTTPException, Query
from training.retrain import retrain_and_save
from database.retrainings_repo import list_retrainings, get_retraining_by_call
import traceback

router = APIRouter()


# ------------------------
# Retreinar modelo
# ------------------------
@router.post("/retrain", tags=["Machine Learning"])
def api_retrain_model(
    model_name: str = Query(..., example="random_forest", description="Nome lógico do modelo"),
    model_version: str = Query(..., example="v1", description="Nova versão do modelo"),
    model_type: str = Query(..., example="sklearn", description="Tipo do modelo (ex: sklearn, tensorflow, pytorch)"),
):
    """
    Retreina o modelo atual e registra a nova versão.
    Retorna informações sobre o modelo treinado.
    """
    try:
        result = retrain_and_save(model_name=model_name, model_version=model_version, model_type=model_type)
        return {
            "status": "success",
            "message": "Modelo retreinado e registrado com sucesso.",
            "model_info": result,
        }
    except Exception as e:
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Erro no retreinamento: {str(e)}")


# ------------------------
# Listar retreinos
# ------------------------
@router.get("/retrainings")
def api_list_retrainings(limit: int = Query(100, le=1000), offset: int = 0):
    """
    Lista os retreinamentos realizados.
    """
    retrainings = list_retrainings(limit=limit, offset=offset)
    return retrainings or []


@router.get("/retrainings/{call_id}")
def api_get_retraining(call_id: str):
    """
    Busca informações detalhadas de um retreinamento pelo call_id.
    """
    retraining = get_retraining_by_call(call_id)
    if not retraining:
        raise HTTPException(status_code=404, detail="Retreinamento não encontrado")
    return retraining