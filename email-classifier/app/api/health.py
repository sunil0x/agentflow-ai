import logging

from fastapi import APIRouter,HTTPException
from app.database.connection import get_connection
router = APIRouter()
logger = logging.getLogger(__name__)

@router.get("/")
def get_api():
    return {"message":"the agentflow api is running","title":"agentflow-ai"}

@router.get("/health")
def get_health():
    try:
        with get_connection() as conn:
            conn.execute("SELECT 1")
    except Exception as error:
        logger.error("health check failed: %s", error)
        raise HTTPException(status_code =503,detail="database unavailable")
    return {"status": "ok", "database": "up"}
    