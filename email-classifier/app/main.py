import psycopg
from fastapi import FastAPI
from fastapi.responses import JSONResponse

from app.api.classify import router as classify_router
from app.api.health import router as health_router

app = FastAPI(title="AgentFlow AI", version="0.1.0")
app.include_router(health_router)
app.include_router(classify_router)


@app.exception_handler(psycopg.Error)
def database_error(request, exc):
    return JSONResponse(status_code=503, content={"detail": "database unavailable"})