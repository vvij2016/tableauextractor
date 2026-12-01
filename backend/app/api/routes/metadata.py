from fastapi import APIRouter, HTTPException
from app.models.schemas import WorkbookMetadata
from app.utils.file_handler import get_upload_path
from app.parser import twb_parser

router = APIRouter()

_cache: dict[str, WorkbookMetadata] = {}


def get_metadata(file_id: str) -> WorkbookMetadata:
    if file_id in _cache:
        return _cache[file_id]

    filepath = get_upload_path(file_id)
    if filepath is None:
        raise HTTPException(status_code=404, detail=f"File not found for id: {file_id}")

    from pathlib import Path
    filename = Path(filepath).name
    # Strip the UUID prefix to get original name (we store as uuid.ext)
    metadata = twb_parser.parse(filepath, file_id, filename)
    _cache[file_id] = metadata
    return metadata


@router.get("/metadata/{file_id}", response_model=WorkbookMetadata)
async def get_workbook_metadata(file_id: str):
    return get_metadata(file_id)
