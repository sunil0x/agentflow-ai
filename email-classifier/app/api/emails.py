from typing import Literal

from fastapi import APIRouter, HTTPException, Path, Query

from app import config
from app.database import emails
from app.providers.base import ProviderResponseError, ProviderUnavailableError
from app.providers.factory import PROVIDERS
from app.schema.classification import ProviderName
from app.schema.dashboard import (
    Category,
    EmailCounts,
    EmailDetail,
    EmailPage,
    EmailUpdate,
    Priority,
    ProviderInfo,
    ReviewStatus,
    UsageStats,
)
from app.services import classification_services

router = APIRouter(tags=["dashboard"])

MAX_BIGINT = 2**63 - 1
EmailId = Path(ge=1, le=MAX_BIGINT)


def _found(row):
    if row is None:
        raise HTTPException(404, "email not found")
    return row


@router.get("/emails", response_model=EmailPage)
def list_emails(
    category: Category | None = None,
    priority: Priority | None = None,
    review_status: ReviewStatus | None = None,
    provider: ProviderName | None = None,
    q: str = Query("", max_length=200, pattern="^[^\x00]*$"),
    sort: Literal["received", "classified"] = "received",
    limit: int = Query(25, ge=1, le=100),
    offset: int = Query(0, ge=0, le=MAX_BIGINT),
):
    items, total = emails.search_emails(
        category=category,
        priority=priority,
        review_status=review_status,
        provider=provider,
        search=q.strip(),
        sort=sort,
        limit=limit,
        offset=offset,
    )
    return {"items": items, "total": total}


@router.get("/stats", response_model=UsageStats)
def stats():
    return emails.usage_stats()


@router.get("/emails/counts", response_model=EmailCounts)
def counts():
    return emails.count_emails()


@router.get("/emails/{email_id}", response_model=EmailDetail)
def email_detail(email_id: int = EmailId):
    return _found(emails.get_email(email_id))


@router.patch("/emails/{email_id}", response_model=EmailDetail)
def update_email(change: EmailUpdate, email_id: int = EmailId):
    if change.category:
        return _found(emails.correct_category(email_id, change.category))
    return _found(emails.set_review_status(email_id, change.review_status))


@router.post("/emails/{email_id}/reclassify", response_model=EmailDetail)
def reclassify(email_id: int = EmailId, provider: ProviderName | None = None):
    try:
        return _found(classification_services.reclassify(email_id, provider))
    except ProviderUnavailableError as error:
        raise HTTPException(503, str(error))
    except ProviderResponseError as error:
        raise HTTPException(502, str(error))


@router.get("/providers", response_model=list[ProviderInfo])
def providers():
    configured = {
        "ollama": True,
        "gemini": bool(config.GEMINI_API_KEY),
        "groq": bool(config.GROQ_API_KEY),
    }
    return [
        {
            "name": name,
            "model": provider.model,
            "configured": configured[name],
            "is_default": name == config.LLM_PROVIDER,
            "is_local": name == "ollama",
        }
        for name, provider in PROVIDERS.items()
    ]
