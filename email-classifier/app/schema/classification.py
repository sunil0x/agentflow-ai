from pydantic import BaseModel,Field
from typing import Literal
from datetime import datetime
from app.schema.email import EmailAnalysis

class ClassifyRequest(BaseModel):
    sender: str
    recipient: str
    subject: str
    date: str
    body: str=Field(min_length =1)


class ClassifyResponse(EmailAnalysis):
    id:int
    created_at: datetime
    review_status: Literal["accepted", "need_review"]
    provider:str
    model: str
    
class HistoryItem(ClassifyResponse):
    sender:str
    recipient: str
    subject:str
    date:str
    body:str
    


    