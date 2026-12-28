from app.api.health import router as health_router
from fastapi import FastAPI

app = FastAPI(title="AgentFlow AI", version="0.1.0")
app.include_router(health_router)