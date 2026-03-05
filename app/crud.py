# create, read, update, delete
from sqlalchemy.orm import Session
from sqlalchemy import and_
from datetime import date
from datetime import datetime
from app import models, schemas

# ---------- Spec-related ----------
def get_spec_by_code(db: Session, sku: str, principal_code: str, component_type: int, code: str):
    return db.query(models.SpecMaster).filter(
        models.SpecMaster.sku == sku,
        models.SpecMaster.principal_code == principal_code,
        models.SpecMaster.component_type == component_type,
        models.SpecMaster.spec_code == code
    ).first() # CHECK FOR EXISTENCE OF THIS CODE IN THE DATABASE - returns the first matching row or None if not found

def get_active_spec(db: Session, sku: str, principal_code: str, component_type: int):
    return db.query(models.SpecMaster).filter(
        models.SpecMaster.sku == sku,
        models.SpecMaster.principal_code == principal_code,
        models.SpecMaster.component_type == component_type,
        models.SpecMaster.implementation_date <= date.today()
    ).order_by(models.SpecMaster.implementation_date.desc()).first()

def get_all_active_specs(db: Session, sku: str, principal_code: str):
    # Fetch all rows for this SKU + principal with implementation_date <= today
    rows = db.query(models.SpecMaster).filter( #filter adds condition where:
        models.SpecMaster.sku == sku, #sku match
        models.SpecMaster.principal_code == principal_code, #principal code match
        models.SpecMaster.implementation_date <= date.today() #implementation date <=today
    ).all() #returns all matching rows

    # Build a dict of the latest per component_type
    latest = {} #empty dict - stores most recent for each comp type of that sku/principal code
    for row in rows: #iterate over all previous filtered rows
        if (row.component_type not in latest) or (row.implementation_date > latest[row.component_type].implementation_date):
            latest[row.component_type] = row
            #if new component type or implementation date is more recent than current latest for that component type, update latest with this row

    # Build result for types 1..8
    result = {}
    for i in range(1, 9): #loop over 1-8 integers (frontend comp type numbers)
        if i in latest:
            result[i] = latest[i].spec_code
        else:
            result[i] = "" #empty string indicating no active spec
    return result #returns dict {1: "CTN-123", 2: "PI-456", ...}

# ---------- Principal/agency ----------
def get_principal_by_code(db: Session, principal_code: str):
    return db.query(models.AgencyMapping).filter(
        models.AgencyMapping.principal_code == principal_code
    ).first()

# ---------- Batch logging ----------
def create_batch_log(db: Session, log_data: schemas.BatchLogRequest): #schemas - pydantic model instance containing data sent from frontend
    db_log = models.BatchLog(
        checker_name=log_data.checker,
        principal_code=log_data.p_code,
        sku=log_data.sku,
        batch_number=log_data.batch,
        follow_up_actions=log_data.follow_up_actions,
        carton_code=log_data.carton,
        pi_code=log_data.pi,
        label_code=log_data.label,
        blister_code=log_data.blister,
        sticker_code=log_data.sticker,
        other1_code=log_data.other1,
        other2_code=log_data.other2,
        other3_code=log_data.other3
    ) #new batchlog instance with data from frontend
    db.add(db_log) #SQLAlchemy will check this object (pending)
    db.commit() #flush all pending changes to database (INSERT statement + id/log_timestamp)
    db.refresh(db_log) #load object from database again to get generated id/log_timestamp
    return db_log

def create_spec(db: Session, spec_data: schemas.AddSpecRequest):
    db_spec = models.SpecMaster(
        sku=spec_data.sku,
        principal_code=spec_data.principal_code,
        component_type=spec_data.component_type,
        spec_code=spec_data.spec_code,
        implementation_date=spec_data.implementation_date   # already a date
    )
    db.add(db_spec)
    db.commit()
    db.refresh(db_spec)
    return db_spec

def get_spec_by_unique_key(db: Session, sku: str, principal_code: str, component_type: int, implementation_date: date):
    return db.query(models.SpecMaster).filter(
        models.SpecMaster.sku == sku,
        models.SpecMaster.principal_code == principal_code,
        models.SpecMaster.component_type == component_type,
        models.SpecMaster.implementation_date == implementation_date
    ).first()

def create_specdoc_log(db: Session, log_data: schemas.BatchLogRequest):
    db_log = models.SpecDocLog(
        checker_name=log_data.checker,
        principal_code=log_data.p_code,
        sku=log_data.sku,
        batch_number=log_data.batch,
        follow_up_actions=log_data.follow_up_actions,
        spec_doc_id=log_data.spec_doc_id,
        carton_code=log_data.carton,
        pi_code=log_data.pi,
        label_code=log_data.label,
        blister_code=log_data.blister,
        sticker_code=log_data.sticker,
        other1_code=log_data.other1,
        other2_code=log_data.other2,
        other3_code=log_data.other3
    )
    db.add(db_log)
    db.commit()
    db.refresh(db_log)
    return db_log

def get_item_by_sku(db: Session, sku: str):
    return db.query(models.ItemMaster).filter(models.ItemMaster.sku == sku).first()