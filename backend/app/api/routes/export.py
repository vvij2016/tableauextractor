from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse
from pathlib import Path

from app.models.schemas import ExportPostgresRequest, ExportPostgresResponse
from app.api.routes.metadata import get_metadata
from app.services.excel_exporter import export_to_excel
from app.config import settings

router = APIRouter()


@router.get("/export/excel/{file_id}")
async def export_excel(file_id: str):
    metadata = get_metadata(file_id)

    export_path = Path(settings.export_dir) / f"{file_id}.xlsx"
    if not export_path.exists():
        Path(settings.export_dir).mkdir(parents=True, exist_ok=True)
        export_to_excel(metadata, settings.export_dir)

    if not export_path.exists():
        raise HTTPException(status_code=500, detail="Failed to generate Excel file")

    return FileResponse(
        path=str(export_path),
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        filename=f"{metadata.filename.rsplit('.', 1)[0]}_metadata.xlsx",
    )


@router.post("/export/postgres/{file_id}", response_model=ExportPostgresResponse)
async def export_postgres(file_id: str, request: ExportPostgresRequest = ExportPostgresRequest()):
    metadata = get_metadata(file_id)

    conn_str = request.connection_string or settings.database_url
    # Convert asyncpg URL to sync for SQLAlchemy core writes
    conn_str = conn_str.replace("postgresql+asyncpg://", "postgresql+psycopg2://")

    try:
        from app.services.pg_writer import write_to_postgres
        row_counts = write_to_postgres(metadata, conn_str)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"PostgreSQL write failed: {str(e)}")

    return ExportPostgresResponse(
        status="success",
        tables_written=list(row_counts.keys()),
        row_counts=row_counts,
    )
