from fastapi import APIRouter,HTTPException
from app.database.connection import get_connection
router = APIRouter()

@router.get("/")
def get_api():
    return {"message":"the agentflow api is running","title":"agentflow-ai"}

@router.get("/health")
def get_health():
    try:
        with get_connection() as conn:
            conn.execute("SELECT 1")
    except Exception:
        raise HTTPException(status_code =503,detail="database unavailble")
    return {"status": "ok", "database": "up"}
    