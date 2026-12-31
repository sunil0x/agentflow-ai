from fastapi import APIRouter, HTTPException, Request

from app.providers.factory import PROVIDERS
from app.schema.dashboard import (
    AppSettings,
    AppSettingsUpdate,
    ProviderInfo,
    ProviderStatus,
)
from app.services import app_settings
from app.services.provider_status import check_providers

router = APIRouter(tags=["dashboard"])


@router.get("/settings", response_model=AppSettings)
def settings():
    return app_settings.get_settings()


@router.patch("/settings", response_model=AppSettings)
def update_settings(update: AppSettingsUpdate, request: Request):
    changes = update.model_dump(exclude_unset=True)
    try:
        saved = app_settings.update_settings(changes)
    except ValueError as error:
        raise HTTPException(409, str(error))
    auto_sync = getattr(request.app.state, "auto_sync", None)
    if auto_sync and "sync_interval_minutes" in changes:
        auto_sync.wake()
    return saved


@router.get("/providers", response_model=list[ProviderInfo])
def providers():
    default = app_settings.get_settings().default_provider
    return [
        {
            "name": name,
            "model": provider.model,
            "configured": app_settings.is_configured(name),
            "is_default": name == default,
            "is_local": name == "ollama",
        }
        for name, provider in PROVIDERS.items()
    ]


@router.get("/providers/status", response_model=list[ProviderStatus])
def provider_status():
    return check_providers()
