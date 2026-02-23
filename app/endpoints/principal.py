from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app import schemas, crud
from app.database import get_db

router = APIRouter()

@router.get("/principal-name", response_model=schemas.PrincipalNameResponse)
def get_principal_name(p_code: str, db: Session = Depends(get_db)):
    if not p_code:
        raise HTTPException(status_code=400, detail="Principal code is required")
    mapping = crud.get_principal_by_code(db, principal_code=p_code)
    if mapping:
        return schemas.PrincipalNameResponse(
            status="success",
            principal_name=mapping.principal_name,
            agency_name=mapping.agency_name
        )
    else:
        return schemas.PrincipalNameResponse(
            status="not_found",
            message="Principal code not found in mapping"
        )