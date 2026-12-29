from pydantic import BaseModel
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
    
    confidence : float
    summary: str
    suggested_reply: str