from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from app.endpoints import specs, principal, batch
from app.endpoints import item

app = FastAPI(title="AMS1 API")  # 👈 Global auth

# Mount static files – this makes files in the "static" folder available at /static
app.mount("/static", StaticFiles(directory="static"), name="static")

# Serve index.html at the root
@app.get("/") #decorator ---> tells FastAPI function below is handler for HTTP GET requests to "/"
def read_root():
    return FileResponse("static/index.html")

# Include your API routers with prefix /api/v1
app.include_router(specs.router, prefix="/api/v1", tags=["specs"])
app.include_router(principal.router, prefix="/api/v1", tags=["principal"])
app.include_router(batch.router, prefix="/api/v1", tags=["batch"])
app.include_router(item.router, prefix="/api/v1", tags=["item"])
