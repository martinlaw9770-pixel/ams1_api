from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.core.config import settings

#Create engine
engine = create_engine(
    settings.DATABASE_URL, #connection string in .env
    pool_pre_ping=True, #check if connection is alive before using
    echo=True #print every sql statement on terminal
)

#Session factory
SessionLocal = sessionmaker(
    autocommit=False, #make change, then call db.commit
    autoflush=False, #don't automatically flush pending changes to db before query
    bind=engine #which database to connect to - use engine created above
)

# session - workspace for db operations - create, read, update, delete
# session queries db --> save changes

def get_db():
    db = SessionLocal() #create new session
    try:
        yield db #yield allows function to be used as a generator - can be paused and resumed - useful for dependency injection in FastAPI
    finally:
        db.close() #close session after use to free up resources