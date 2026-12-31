from pydantic import BaseModel, Field
from typing import Literal


class Attachment(BaseModel):
    name: str = Field(max_length=255)
    type: str = Field(max_length=255)
    size: int = Field(ge=0)


class EmailInput(BaseModel):
    sender:str
    recipient:str
    subject:str
    date:str
    body:str
    attachments: list[Attachment] = []
    
class EmailAnalysis(BaseModel):
    category: Literal[
        'work',
        'personal',
        'promotional',
        'spam'
    ]
    
    priority:Literal[
        'high',
        'medium',
        'low'
    ]
    
    confidence : float = Field(ge=0, le=1)
    summary: str
    suggested_reply: str