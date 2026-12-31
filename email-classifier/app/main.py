import logging
import time
from contextlib import asynccontextmanager

import psycopg
from fastapi import FastAPI,Depends
from fastapi.responses import JSONResponse

from app.api.classify import router as classify_router
from app.api.emails import router as emails_router
from app.api.gmail import messages_router as gmail_messages_router
from app.api.gmail import router as gmail_router
from app.api.health import router as health_router
from app.api.session import router as session_router
from app.api.settings import router as settings_router
from app.config import LOG_LEVEL
from app.dashboard import DIST, Dashboard

from app.security.access import require_api_key
from app.services.auto_sync import AutoSync

# LOG_LEVEL applies to our code only. Third-party libraries stay at WARNING,
# because their debug logs include request bodies, and so email content.
logging.basicConfig(format="%(asctime)s %(levelname)s %(name)s: %(message)s")
logging.getLogger("app").setLevel(LOG_LEVEL)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app):
    app.state.auto_sync = AutoSync()
    app.state.auto_sync.start()
    yield
    app.state.auto_sync.stop()


app = FastAPI(title="AgentFlow AI", version="0.1.0", lifespan=lifespan)
app.include_router(health_router)
app.include_router(classify_router, dependencies=[Depends(require_api_key)])
app.include_router(gmail_router)
app.include_router(gmail_messages_router, dependencies=[Depends(require_api_key)])
app.include_router(session_router)
app.include_router(emails_router, dependencies=[Depends(require_api_key)])
app.include_router(settings_router, dependencies=[Depends(require_api_key)])
if DIST.is_dir():
    app.mount("/app", Dashboard(directory=DIST, html=True))


@app.middleware("http")
async def log_requests(request, call_next):
    start = time.perf_counter()
    response = await call_next(request)
    logger.info(
        "%s %s -> %s in %.2fs",
        request.method,
        request.url.path,
        response.status_code,
        time.perf_counter() - start,
    )
    return response


@app.exception_handler(psycopg.Error)
def database_error(request, exc):
    # Connection errors are safe to log in full; other messages can quote the row.
    if isinstance(exc, psycopg.OperationalError):
        logger.error("database unavailable: %s", exc)
        return JSONResponse(status_code=503, content={"detail": "database unavailable"})
    logger.error("database error: %s (sqlstate=%s)", type(exc).__name__, exc.sqlstate)
    return JSONResponse(status_code=500, content={"detail": "database error"})