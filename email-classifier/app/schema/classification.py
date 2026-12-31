from pydantic import BaseModel, ConfigDict, Field, field_validator
from typing import Literal
from datetime import datetime
from app.schema.email import Attachment, EmailAnalysis


ProviderName = Literal['ollama','groq','gemini']
class ClassifyRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    sender: str = Field(min_length=1, max_length=320)
    recipient: str = Field(min_length=1, max_length=2000)
    subject: str = Field(max_length=1000)
    date: str = Field(max_length=100)
    body: str = Field(min_length=1, max_length=20_000)
    attachments: list[Attachment] = Field(default=[], max_length=20)
    received_at: datetime | None = None

    @field_validator("sender", "recipient", "subject", "date", "body")
    @classmethod
    def reject_null_characters(cls, value: str) -> str:
        # PostgreSQL text columns cannot store them.
        if "\x00" in value:
            raise ValueError("must not contain null characters")
        return value


class GmailMessage(ClassifyRequest):
    id: str


class ClassifyResponse(EmailAnalysis):
    id:int
    created_at: datetime
    review_status: Literal["accepted", "need_review"]
    provider:str
    model: str


class SyncedEmail(ClassifyResponse):
    sender: str
    subject: str
    received_at: datetime | None = None
    attachments: list[Attachment] = []


class SyncResult(BaseModel):
    classified: list[SyncedEmail]
    already_classified: int
    failed: int
    stopped: str | None
    
class HistoryItem(ClassifyResponse):
    sender:str
    recipient: str
    subject:str
    date:str
    body:str
    attachments: list[Attachment] = []
    received_at: datetime | None = None
    


    