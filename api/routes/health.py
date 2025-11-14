from fastapi import APIRouter

router = APIRouter()

@router.get("/")
def api_health_check():
    return {"status": "ok"}
