from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app import schemas, crud
from app.database import get_db

router = APIRouter()

@router.get("/item-description", response_model=schemas.ItemDescriptionResponse)
def get_item_description(sku: str, db: Session = Depends(get_db)):
    item = crud.get_item_by_sku(db, sku=sku)
    if item:
        return schemas.ItemDescriptionResponse(
            status="success",
            description=item.description
        )
    else:
        return schemas.ItemDescriptionResponse(
            status="not_found",
            description=None,
            message="SKU not found in item master"
        )