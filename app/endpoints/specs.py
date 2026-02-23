from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app import schemas, crud
from app.database import get_db
import os
from datetime import datetime

# Simple password check – you can set this via environment variable
ADD_SPEC_PASSWORD = os.getenv("ADD_SPEC_PASSWORD", "admin123")

router = APIRouter()

@router.post("/check-spec", response_model=schemas.SpecCheckResponse)
def check_spec(request: schemas.SpecCheckRequest, db: Session = Depends(get_db)):
    # Step 1: Does the code exist at all?
    exists = crud.get_spec_by_code(
        db,
        sku=request.sku,
        principal_code=request.p_code,
        component_type=request.type,
        code=request.code
    )
    if not exists:
        return schemas.SpecCheckResponse(status="NOT_FOUND")

    # Step 2: Get the active spec
    active = crud.get_active_spec(
        db,
        sku=request.sku,
        principal_code=request.p_code,
        component_type=request.type
    )

    if active and active.spec_code == request.code:
        return schemas.SpecCheckResponse(status="ACTIVE")
    else:
        return schemas.SpecCheckResponse(status="ON-HOLD")

@router.get("/active-specs", response_model=schemas.ActiveSpecsResponse)
def get_active_specs(sku: str, p_code: str, db: Session = Depends(get_db)):
    if not sku or not p_code:
        raise HTTPException(status_code=400, detail="Missing SKU or principal code")
    specs_dict = crud.get_all_active_specs(db, sku=sku, principal_code=p_code)
    return schemas.ActiveSpecsResponse(status="success", specs=specs_dict)


@router.post("/add-spec", response_model=schemas.AddSpecResponse)
def add_spec(request: schemas.AddSpecRequest, db: Session = Depends(get_db)):
    if request.password != ADD_SPEC_PASSWORD:
        raise HTTPException(status_code=403, detail="Invalid password")

    # request.implementation_date is now a date object
    existing = crud.get_spec_by_unique_key(
        db,
        sku=request.sku,
        principal_code=request.principal_code,
        component_type=request.component_type,
        implementation_date=request.implementation_date
    )
    if existing:
        raise HTTPException(
            status_code=409,
            detail="Another spec ID with this implementation date already exists for this product. Please double-check or contact administrator."
        )

    try:
        crud.create_spec(db, request)
        return schemas.AddSpecResponse(status="success")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))