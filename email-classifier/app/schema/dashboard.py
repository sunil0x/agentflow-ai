from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field, model_validator

from app.schema.classification import ProviderName
from app.schema.email import Attachment

Category = Literal["work", "personal", "promotional", "spam"]
Priority = Literal["high", "medium", "low"]
ReviewStatus = Literal["accepted", "need_review"]


class EmailSummary(BaseModel):
    id: int
    sender: str
    subject: str
    preview: str
    received_at: datetime | None
    classified_at: datetime
    label: Category
    category: Category
    corrected_category: Category | None
    priority: Priority
    confidence: float
    review_status: ReviewStatus
    provider: str
    model: str
    latency_ms: int | None
    attachments: list[Attachment]


class EmailPage(BaseModel):
    items: list[EmailSummary]
    total: int


class ProviderUsage(BaseModel):
    provider: str
    model: str
    emails: int
    average_latency_ms: int | None


class UsageStats(BaseModel):
    usage: list[ProviderUsage]
    failed: int


class SyncStatus(BaseModel):
    connected: bool
    email: str | None
    running: bool
    last_sync_at: datetime | None
    last_error: str | None
    interval_minutes: float | None


class EmailDetail(BaseModel):
    id: int
    sender: str
    recipient: str
    subject: str
    body: str
    received_at: datetime | None
    classified_at: datetime
    label: Category
    category: Category
    corrected_category: Category | None
    priority: Priority
    confidence: float
    summary: str
    suggested_reply: str
    review_status: ReviewStatus
    provider: str
    model: str
    latency_ms: int | None
    attachments: list[Attachment]


class EmailCounts(BaseModel):
    total: int
    work: int
    personal: int
    promotional: int
    spam: int
    need_review: int


class EmailUpdate(BaseModel):
    category: Category | None = None
    review_status: ReviewStatus | None = None

    @model_validator(mode="after")
    def exactly_one_change(self):
        if (self.category is None) == (self.review_status is None):
            raise ValueError("send either category or review_status")
        return self


class ProviderInfo(BaseModel):
    name: ProviderName
    model: str
    configured: bool
    is_default: bool
    is_local: bool


class ProviderStatus(BaseModel):
    name: ProviderName
    status: Literal["ready", "error", "not_configured"]
    detail: str | None


class AppSettings(BaseModel):
    default_provider: ProviderName
    sync_interval_minutes: float | None  # None means automatic sync is off
    review_threshold: float


class AppSettingsUpdate(BaseModel):
    """Only the fields that are sent are changed."""

    default_provider: ProviderName = "ollama"
    sync_interval_minutes: float | None = Field(None, ge=1, le=1440)
    review_threshold: float = Field(0.8, ge=0, le=1)

    @model_validator(mode="after")
    def at_least_one_change(self):
        if not self.model_fields_set:
            raise ValueError("send at least one setting")
        return self
