from fastapi import FastAPI
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database.session import engine
from database import models
from backend.api import issues

# Create database tables
models.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="AI Website Maintenance & Issue Management Agent",
    description="API for managing website issues and AI classification",
    version="1.0.0"
)

app.include_router(issues.router, prefix="/api/v1/issues", tags=["Issues"])

@app.get("/")
def read_root():
    return {"message": "Welcome to the AI Issue Management API"}

@app.get("/health")
def health_check():
    return {"status": "ok"}
