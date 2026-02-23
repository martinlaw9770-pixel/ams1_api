from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app import schemas, crud
from app.database import get_db

router = APIRouter()

@router.post("/log-batch", response_model=schemas.BatchLogResponse)
def log_batch(request: schemas.BatchLogRequest, db: Session = Depends(get_db)):
    try:
        # Always log to batch_log
        crud.create_batch_log(db, request)
        # If spec_doc_id is provided (non‑empty string), also log to specdoc_log
        if request.spec_doc_id:
            crud.create_specdoc_log(db, request)
        return schemas.BatchLogResponse(status="success")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))