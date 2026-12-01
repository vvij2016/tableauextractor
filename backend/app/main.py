from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.api.routes import upload, metadata, export

app = FastAPI(
    title="Tableau Extractor API",
    description="Parse Tableau TWB/TWBX files and extract metadata",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(upload.router, prefix="/api", tags=["upload"])
app.include_router(metadata.router, prefix="/api", tags=["metadata"])
app.include_router(export.router, prefix="/api", tags=["export"])


@app.get("/health")
async def health():
    return {"status": "ok"}
