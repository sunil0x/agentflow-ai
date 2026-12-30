from fastapi import APIRouter, HTTPException, Path, Query

from app.database.history import get_by_id, list_history
from app.providers.base import ProviderResponseError, ProviderUnavailableError
from app.schema.classification import ClassifyRequest, ClassifyResponse, HistoryItem,ProviderName
from app.services.classification_services import classify_and_save

router = APIRouter()

MAX_BIGINT = 2**63 - 1


@router.post("/classify", response_model=ClassifyResponse)
def classify(request: ClassifyRequest,provider: ProviderName | None= None):
    try:
        return classify_and_save(request,provider)
    except ProviderUnavailableError as error:
        raise HTTPException(503, str(error))
    except ProviderResponseError as error:
        raise HTTPException(502, str(error))


@router.get("/history", response_model=list[HistoryItem])
def history(
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0, le=MAX_BIGINT),
):
    return list_history(limit, offset)


@router.get("/history/{classification_id}", response_model=HistoryItem)
def history_item(classification_id: int = Path(le=MAX_BIGINT)):
    row = get_by_id(classification_id)
    if row is None:
        raise HTTPException(404, "classification not found")
    return row