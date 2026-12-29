from pydantic import BaseModel, Field
from typing import Literal


class EmailInput(BaseModel):
    sender:str
    recipient:str
    subject:str
    date:str
    body:str
    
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