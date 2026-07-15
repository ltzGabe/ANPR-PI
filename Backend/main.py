from fastapi import FastAPI
from database import engine, Base
from routers import detection
import models
from fastapi.middleware.cors import CORSMiddleware

# Create tables
#Base.metadata.create_all(bind=engine)

app = FastAPI(title="ANPR-PI API", description="API for Automatic Number Plate Recognition using Raspberry Pi", version="1.0.0")
models.Base.metadata.create_all(bind=engine)

# Include routers
app.include_router(detection.router)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000",
                   "http://127.0.0.1:3000"],  
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def root():
    return {"message": "API is running"}