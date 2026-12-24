from pydantic import BaseModel
from typing import Literal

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