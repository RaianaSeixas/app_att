import os
from typing import Optional
from fastapi import APIRouter, HTTPException, Query
from database.model_repo import (
    get_active_model,
    get_model_by_version,
    list_existing_models,
    set_active_model,
    switch_active_model,
)
from database.connection import get_connection 

router = APIRouter()

# ------------------------
# Listar modelos existentes (sem histórico duplicado)
# ------------------------
@router.get("/models")
def api_list_models():
    """
    Retorna apenas os modelos existentes (sem duplicatas).
    """
    models = list_existing_models()
    return models or []


# ------------------------
# Modelo ativo
# ------------------------
@router.get("/model/active")
def api_get_active_model():
    """
    Retorna apenas o modelo ativo.
    """
    model = get_active_model()
    if not model:
        raise HTTPException(status_code=404, detail="Nenhum modelo ativo encontrado")
    return model


# ------------------------
# Listar modelo por versão
# ------------------------
@router.get("/models/version/{version}")
def api_get_model_by_version(version: str):
    """
    Retorna o modelo mais recente para uma versão específica.
    """
    m = get_model_by_version(version)
    if not m:
        raise HTTPException(status_code=404, detail="Model not found")
    return m


# ------------------------
# Alternar modelo ativo
# ------------------------
@router.put("/model/switch/{model_id}")
def api_switch_active_model(model_id: int):
    """
    Alterna o modelo ativo para um model_id específico.
    """
    success = switch_active_model(model_id)
    if not success:
        raise HTTPException(status_code=404, detail="Model ID não encontrado")
    return {"activated_model_id": model_id}


# ------------------------
# Registrar novo modelo
# ------------------------
@router.post("/model/register")
def api_register_model(
    model_name: str = Query(..., example="random_forest", description="Nome lógico do modelo"),
    model_version: str = Query(..., example="v1", description="Versão do modelo"),
    model_type: str = Query(..., example="sklearn", description="Tipo do modelo (ex: sklearn, tensorflow, pytorch)"),
    model_path: str = Query(..., example="models/model_v1.pkl", description="Caminho completo do arquivo do modelo"),
):
    """
    Registra um novo modelo e define como ativo.
    """
    if not os.path.exists(model_path):
        raise HTTPException(status_code=400, detail="Arquivo de modelo não encontrado")

    model_id = set_active_model(model_name, model_version, model_path, model_type=model_type)
    return {
        "registered": True,
        "model_id": model_id,
        "model_name": model_name,
        "model_version": model_version,
        "model_type": model_type,
    }


# ------------------------
# Deletar modelo por versão
# ------------------------
@router.delete("/models/version/{version}")
def api_delete_model_by_version(
    version: str,
    force: Optional[bool] = Query(False, description="Se true, deleta mesmo que seja o ativo (cuidado)")
):
    """
    Deleta um registro de modelo pelo campo model_version.
    """
    conn = get_connection()
    cur = conn.cursor()

    # Verifica ativo atual
    cur.execute("SELECT id FROM models WHERE is_active = 1 ORDER BY id DESC LIMIT 1")
    active_row = cur.fetchone()
    active_id = active_row["id"] if active_row else None

    # Busca modelo alvo
    cur.execute("SELECT id FROM models WHERE model_version = ? ORDER BY id DESC LIMIT 1", (version,))
    target = cur.fetchone()
    if not target:
        conn.close()
        raise HTTPException(status_code=404, detail="Model version not found")

    target_id = target["id"]
    if not force and target_id == active_id:
        conn.close()
        raise HTTPException(status_code=400, detail="Model is currently active. Use ?force=true to delete.")

    cur.execute("DELETE FROM models WHERE model_version = ?", (version,))
    conn.commit()
    changed = cur.rowcount
    conn.close()

    if changed == 0:
        raise HTTPException(status_code=404, detail="No model deleted (maybe already removed)")
    return {"deleted": True, "model_version": version}


# ------------------------
# Deletar modelo por id
# ------------------------
@router.delete("/models/id/{model_id}")
def api_delete_model_by_id(
    model_id: int,
    force: Optional[bool] = Query(False, description="Se true, deleta mesmo que seja o ativo")
):
    """
    Deleta um modelo pelo campo model_id.
    """
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("SELECT id FROM models WHERE is_active = 1 ORDER BY id DESC LIMIT 1")
    active_row = cur.fetchone()
    active_id = active_row["id"] if active_row else None

    cur.execute("SELECT id, model_version FROM models WHERE id = ? LIMIT 1", (model_id,))
    target = cur.fetchone()
    if not target:
        conn.close()
        raise HTTPException(status_code=404, detail="Model id not found")

    if not force and model_id == active_id:
        conn.close()
        raise HTTPException(status_code=400, detail="Model is currently active. Use ?force=true to delete.")

    cur.execute("DELETE FROM models WHERE id = ?", (model_id,))
    conn.commit()
    changed = cur.rowcount
    model_version = target["model_version"]
    conn.close()

    if changed == 0:
        raise HTTPException(status_code=404, detail="No model deleted (maybe already removed)")
    return {"deleted": True, "model_id": model_id, "model_version": model_version}