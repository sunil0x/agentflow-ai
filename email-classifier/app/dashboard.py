"""Serve the built dashboard (frontend/dist) at /app."""

from pathlib import Path

from starlette.exceptions import HTTPException
from starlette.staticfiles import StaticFiles

DIST = Path(__file__).resolve().parents[2] / "frontend" / "dist"


class Dashboard(StaticFiles):
    async def get_response(self, path, scope):
        try:
            response = await super().get_response(path, scope)
        except HTTPException as error:
            # Pages such as /app/inbox/5 exist only in the browser.
            if error.status_code != 404 or path.startswith("assets"):
                raise
            response = await super().get_response("index.html", scope)
        if response.headers.get("content-type", "").startswith("text/html"):
            # Otherwise the browser may keep an old page after a new build.
            response.headers["cache-control"] = "no-cache"
        return response
