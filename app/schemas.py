# This file defines the request and response schemas for the FastAPI application using Pydantic models. These schemas are used to validate incoming requests and structure outgoing responses, ensuring that the API behaves predictably and provides clear feedback to clients.
from pydantic import BaseModel
from datetime import date

class SpecCheckRequest(BaseModel):
    sku: str
    p_code: str #principal_code
    type: int #component_type
    code: str

class SpecCheckResponse(BaseModel):
    status: str   # "ACTIVE", "ON-HOLD", "NOT_FOUND", "ERROR"
    message: str | None = None   # optional error message

class PrincipalNameRequest(BaseModel):
    p_code: str

class PrincipalNameResponse(BaseModel):
    status: str   # "success", "not_found", "error"
    principal_name: str | None = None
    agency_name: str | None = None
    message: str | None = None

class BatchLogResponse(BaseModel):
    status: str   # "success" or "error"
    message: str | None = None

class ActiveSpecsResponse(BaseModel):
    status: str   # "success" or "error"
    specs: dict[int, str]   # e.g. {1: "CTN-123", 2: "PI-456", ...}
    message: str | None = None

class ErrorResponse(BaseModel):
    status: str = "error"
    message: str

class AddSpecRequest(BaseModel):
    password: str
    sku: str
    principal_code: str
    component_type: int
    spec_code: str
    implementation_date: date  # format YYYY-MM-DD

class AddSpecResponse(BaseModel):
    status: str
    message: str | None = None

class BatchLogRequest(BaseModel):
    checker: str
    p_code: str
    sku: str
    batch: str
    spec_doc_id: str | None = None
    follow_up_actions: str | None = None   # new optional field
    carton: str
    pi: str
    label: str
    blister: str
    sticker: str
    other1: str
    other2: str
    other3: str

class ItemDescriptionResponse(BaseModel):
    status: str  # "success" or "not_found"
    description: str | None = None
    message: str | None = None

#define request schemas - tell fasAPI what to expect and validate
# defined response schemas - standardize API responses, make it easier for clients to handle responses, and provide clear error messages when something goes wrong