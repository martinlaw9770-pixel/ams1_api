import pytest
from datetime import date
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app
from app.database import get_db
from app import models

# Use an in-memory SQLite database for tests
SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},  # needed for SQLite
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Create the database tables
models.Base.metadata.create_all(bind=engine)

def override_get_db():
    """Override the dependency to use the test database."""
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

@pytest.fixture
def client():
    """Provide a TestClient instance for the app."""
    with TestClient(app) as test_client:
        yield test_client

@pytest.fixture
def db_session():
    """Provide a database session with seeded test data."""
    db = TestingSessionLocal()

    # Insert test data
    spec1 = models.SpecMaster(
        sku="TEST-SKU",
        principal_code="1",
        component_type=1,
        spec_code="ACTIVE-CODE-123",
        implementation_date=date(2023, 1, 1)
    )
    spec2 = models.SpecMaster(
        sku="TEST-SKU",
        principal_code="1",
        component_type=1,
        spec_code="OLD-CODE-999",
        implementation_date=date(2020, 1, 1)
    )
    db.add_all([spec1, spec2])
    db.commit()

    # In conftest.py, inside db_session fixture:
    mapping = models.AgencyMapping(
        principal_code="1",
        principal_name="Test Principal",
        agency_name="Test Agency"
    )
    db.add(mapping)
    db.commit()

    yield db

    # Clean up: delete all data after the test
    for table in reversed(models.Base.metadata.sorted_tables):
        db.execute(table.delete())
    db.commit()
    db.close()