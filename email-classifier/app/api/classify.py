import requests
from fastapi import APIRouter, HTTPException, Query
from pydantic import ValidationError

from app.database.history import get_by_id, list_history
from app.schema.classification import ClassifyRequest, ClassifyResponse, HistoryItem
from app.services.classification_services import classify_and_save

router = APIRouter()


@router.post("/classify", response_model=ClassifyResponse)
def classify(request: ClassifyRequest):
    try:
        return classify_and_save(request)
    # ValidationError is a kind of ValueError, so it must come first
    except ValidationError:
        raise HTTPException(502, "model returned an invalid answer")
    except (requests.ConnectionError, requests.Timeout):
        raise HTTPException(503, "ollama is unavailable")
    except requests.RequestException:
        raise HTTPException(502, "ollama request failed")
    except ValueError:
        raise HTTPException(422, "email content cannot be empty")


@router.get("/history", response_model=list[HistoryItem])
def history(limit: int = Query(20, ge=1, le=100), offset: int = Query(0, ge=0)):
    return list_history(limit, offset)


@router.get("/history/{classification_id}", response_model=HistoryItem)
def history_item(classification_id: int):
    row = get_by_id(classification_id)
    if row is None:
        raise HTTPException(404, "classification not found")
    return row