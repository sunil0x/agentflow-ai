from fastapi import APIRouter, HTTPException, Query

from app.database.history import get_by_id, list_history
from app.providers.base import ProviderResponseError, ProviderUnavailableError
from app.schema.classification import ClassifyRequest, ClassifyResponse, HistoryItem
from app.services.classification_services import classify_and_save

router = APIRouter()


@router.post("/classify", response_model=ClassifyResponse)
def classify(request: ClassifyRequest):
    try:
        return classify_and_save(request)
    except ProviderUnavailableError as error:
        raise HTTPException(503, str(error))
    except ProviderResponseError as error:
        raise HTTPException(502, str(error))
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