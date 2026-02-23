import time
from app import models

def test_check_spec(client, db_session):
    payload = {
        "sku": "TEST-SKU",
        "p_code": "1",
        "type": 1,
        "code": "ACTIVE-CODE-123"
    }
    response = client.post("/api/v1/check-spec", json=payload)
    assert response.status_code == 200
    assert response.json()["status"] == "ACTIVE"

def test_active_specs(client, db_session):
    specs_in_db = db_session.query(models.SpecMaster).all()
    print(f"Specs in DB: {[(s.sku, s.spec_code) for s in specs_in_db]}")

    response = client.get("/api/v1/active-specs?sku=TEST-SKU&p_code=1")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "success"
    # Access with string key, not integer
    assert "1" in data["specs"], f"Key '1' not found in specs: {data['specs']}"
    assert data["specs"]["1"] == "ACTIVE-CODE-123"

def test_principal_name(client, db_session):
    response = client.get("/api/v1/principal-name?p_code=1")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "success"
    assert data["principal_name"] == "Test Principal"
    assert data["agency_name"] == "Test Agency"

def test_principal_name_not_found(client, db_session):
    response = client.get("/api/v1/principal-name?p_code=999")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "not_found"
    assert data["principal_name"] is None
    assert data["agency_name"] is None

def test_log_batch(client, db_session):
    payload = {
        "checker": "Tester",
        "p_code": "1",
        "sku": "TEST-SKU",
        "batch": "BATCH001",
        "carton": "ACTIVE-CODE-123",
        "pi": "",
        "label": "",
        "blister": "",
        "sticker": "",
        "other1": "",
        "other2": "",
        "other3": ""
    }
    response = client.post("/api/v1/log-batch", json=payload)
    assert response.status_code == 200
    assert response.json()["status"] == "success"

    # Optional: verify that a row was inserted in the batch_log table
    # You can query the database using the same db_session
    # from sqlalchemy import select
    # result = db_session.execute(select(models.BatchLog)).scalar_one()
    # assert result.checker_name == "Tester"


def test_add_spec(client, db_session):
    payload = {
        "password": "admin123",
        "sku": "TEST-SKU",
        "principal_code": "1",
        "component_type": 2,  # PI
        "spec_code": "NEW-PI-CODE",
        "implementation_date": "2025-01-01"
    }
    response = client.post("/api/v1/add-spec", json=payload)
    if response.status_code != 200:
        print(response.text)  # ← see the actual error detail
    assert response.status_code == 200
    assert response.json()["status"] == "success"
    # Verify the spec was inserted
    from app.crud import get_spec_by_code
    # Need a session; you can use db_session
    spec = get_spec_by_code(db_session, "TEST-SKU", "1", 2, "NEW-PI-CODE")
    assert spec is not None
    assert spec.spec_code == "NEW-PI-CODE"

def test_response_time(client):
    start = time.perf_counter()
    response = client.get("/api/v1/active-specs?sku=TEST-SKU&p_code=1")
    end = time.perf_counter()
    duration = end - start
    print(f"Response time: {duration:.4f} seconds")
    assert duration < 0.5  # example threshold: must be under 500ms
    assert response.status_code == 200

# ---------- Additional Tests for Error Cases ----------

def test_check_spec_not_found(client, db_session):
    """Test that a non‑existent code returns NOT_FOUND."""
    payload = {
        "sku": "TEST-SKU",
        "p_code": "1",
        "type": 1,
        "code": "NON-EXISTENT-CODE"
    }
    response = client.post("/api/v1/check-spec", json=payload)
    assert response.status_code == 200
    assert response.json()["status"] == "NOT_FOUND"

def test_check_spec_on_hold(client, db_session):
    """Test that an old code (not active) returns ON-HOLD."""
    payload = {
        "sku": "TEST-SKU",
        "p_code": "1",
        "type": 1,
        "code": "OLD-CODE-999"
    }
    response = client.post("/api/v1/check-spec", json=payload)
    assert response.status_code == 200
    assert response.json()["status"] == "ON-HOLD"

def test_check_spec_missing_fields(client):
    """Test that missing required fields return 422 validation error."""
    # Missing sku
    payload = {"p_code": "1", "type": 1, "code": "ACTIVE-CODE-123"}
    response = client.post("/api/v1/check-spec", json=payload)
    assert response.status_code == 422

    # Missing p_code
    payload = {"sku": "TEST-SKU", "type": 1, "code": "ACTIVE-CODE-123"}
    response = client.post("/api/v1/check-spec", json=payload)
    assert response.status_code == 422

    # Missing type
    payload = {"sku": "TEST-SKU", "p_code": "1", "code": "ACTIVE-CODE-123"}
    response = client.post("/api/v1/check-spec", json=payload)
    assert response.status_code == 422

    # Missing code
    payload = {"sku": "TEST-SKU", "p_code": "1", "type": 1}
    response = client.post("/api/v1/check-spec", json=payload)
    assert response.status_code == 422

def test_check_spec_invalid_type(client):
    """Test that sending a non‑integer type returns 422."""
    payload = {
        "sku": "TEST-SKU",
        "p_code": "1",
        "type": "one",  # string instead of int
        "code": "ACTIVE-CODE-123"
    }
    response = client.post("/api/v1/check-spec", json=payload)
    assert response.status_code == 422

def test_active_specs_missing_params(client):
    """Test that missing query parameters return 422 validation error."""
    # No parameters
    response = client.get("/api/v1/active-specs")
    assert response.status_code == 422
    data = response.json()
    assert isinstance(data["detail"], list)
    # Should have errors for both 'sku' and 'p_code'
    missing_fields = {err["loc"][-1] for err in data["detail"]}
    assert missing_fields == {"sku", "p_code"}

    # Missing p_code
    response = client.get("/api/v1/active-specs?sku=TEST-SKU")
    assert response.status_code == 422
    data = response.json()
    assert len(data["detail"]) == 1
    assert data["detail"][0]["loc"][-1] == "p_code"

    # Missing sku
    response = client.get("/api/v1/active-specs?p_code=1")
    assert response.status_code == 422
    data = response.json()
    assert len(data["detail"]) == 1
    assert data["detail"][0]["loc"][-1] == "sku"

def test_log_batch_missing_fields(client):
    # Valid payload for reference
    full_payload = {
        "checker": "Tester",
        "p_code": "1",
        "sku": "TEST-SKU",
        "batch": "BATCH001",
        "carton": "ACTIVE-CODE-123",
        "pi": "",
        "label": "",
        "blister": "",
        "sticker": "",
        "other1": "",
        "other2": "",
        "other3": ""
    }
    # Remove each required field one by one
    required_fields = ["checker", "p_code", "sku", "batch"]
    for field in required_fields:
        payload = full_payload.copy()
        del payload[field]
        response = client.post("/api/v1/log-batch", json=payload)
        assert response.status_code == 422, f"Field {field} missing should give 422"

def test_add_spec_wrong_password(client):
    """Test that adding a spec with wrong password returns 403."""
    payload = {
        "password": "wrongpassword",
        "sku": "TEST-SKU",
        "principal_code": "1",
        "component_type": 2,
        "spec_code": "NEW-PI-CODE",
        "implementation_date": "2025-01-01"
    }
    response = client.post("/api/v1/add-spec", json=payload)
    assert response.status_code == 403
    assert response.json()["detail"] == "Invalid password"

def test_add_spec_missing_password(client):
    """Test that missing password returns 422."""
    payload = {
        "sku": "TEST-SKU",
        "principal_code": "1",
        "component_type": 2,
        "spec_code": "NEW-PI-CODE",
        "implementation_date": "2025-01-01"
    }
    response = client.post("/api/v1/add-spec", json=payload)
    assert response.status_code == 422

def test_add_spec_invalid_date_format(client):
    """Test that an invalid date string returns 422 (since schema uses date)."""
    payload = {
        "password": "admin123",
        "sku": "TEST-SKU",
        "principal_code": "1",
        "component_type": 2,
        "spec_code": "NEW-PI-CODE",
        "implementation_date": "01-01-2025"  # wrong format
    }
    response = client.post("/api/v1/add-spec", json=payload)
    assert response.status_code == 422

def test_add_spec_duplicate(client, db_session):
    # First insertion succeeds
    payload1 = {
        "password": "admin123",
        "sku": "TEST-SKU",
        "principal_code": "1",
        "component_type": 3,
        "spec_code": "DUPLICATE-TEST",
        "implementation_date": "2025-02-01"
    }
    response1 = client.post("/api/v1/add-spec", json=payload1)
    assert response1.status_code == 200

    # Second insertion with same unique key should return 409
    payload2 = {
        "password": "admin123",
        "sku": "TEST-SKU",
        "principal_code": "1",
        "component_type": 3,
        "spec_code": "ANOTHER-CODE",
        "implementation_date": "2025-02-01"
    }
    response2 = client.post("/api/v1/add-spec", json=payload2)
    assert response2.status_code == 409
    data = response2.json()
    print("Actual detail:", repr(data["detail"]))  # add this line
    # Check the exact message
    assert "already exists" in data["detail"]
    assert data["detail"] == "Another spec ID with this implementation date already exists for this product. Please double-check or contact administrator."

def test_log_batch_with_specdoc(client, db_session):
    payload = {
        "checker": "Tester",
        "p_code": "1",
        "sku": "TEST-SKU",
        "batch": "BATCH001",
        "spec_doc_id": "DOC-123",
        "carton": "ACTIVE-CODE-123",
        "pi": "",
        "label": "",
        "blister": "",
        "sticker": "",
        "other1": "",
        "other2": "",
        "other3": ""
    }
    response = client.post("/api/v1/log-batch", json=payload)
    assert response.status_code == 200
    assert response.json()["status"] == "success"

    # Verify batch_log entry
    batch_entry = db_session.query(models.BatchLog).first()
    assert batch_entry is not None
    assert batch_entry.checker_name == "Tester"

    # Verify specdoc_log entry
    specdoc_entry = db_session.query(models.SpecDocLog).first()
    assert specdoc_entry is not None
    assert specdoc_entry.spec_doc_id == "DOC-123"
    assert specdoc_entry.checker_name == "Tester"

def test_log_batch_with_follow_up(client, db_session):
    payload = {
        "checker": "Tester",
        "p_code": "1",
        "sku": "TEST-SKU",
        "batch": "BATCH001",
        "spec_doc_id": "DOC-123",
        "follow_up_actions": "Check expiry date",
        "carton": "ACTIVE-CODE-123",
        "pi": "",
        "label": "",
        "blister": "",
        "sticker": "",
        "other1": "",
        "other2": "",
        "other3": ""
    }
    response = client.post("/api/v1/log-batch", json=payload)
    assert response.status_code == 200

    batch_entry = db_session.query(models.BatchLog).first()
    assert batch_entry.follow_up_actions == "Check expiry date"

    specdoc_entry = db_session.query(models.SpecDocLog).first()
    assert specdoc_entry.follow_up_actions == "Check expiry date"