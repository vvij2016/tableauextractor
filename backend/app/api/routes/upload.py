from fastapi import APIRouter, UploadFile, File, HTTPException
from app.models.schemas import UploadResponse
from app.utils.file_handler import save_upload

router = APIRouter()

ALLOWED_EXTENSIONS = {".twb", ".twbx"}


@router.post("/upload", response_model=UploadResponse)
async def upload_file(file: UploadFile = File(...)):
    filename = file.filename or ""
    suffix = "." + filename.rsplit(".", 1)[-1].lower() if "." in filename else ""

    if suffix not in ALLOWED_EXTENSIONS:
        raise HTTPException(status_code=400, detail=f"Only .twb and .twbx files are supported. Got: {suffix}")

    file_id, _, file_type = save_upload(file)
    return UploadResponse(file_id=file_id, filename=filename, file_type=file_type)
