import uuid
import shutil
from pathlib import Path
from fastapi import UploadFile

from app.config import settings


def save_upload(file: UploadFile) -> tuple[str, str, str]:
    file_id = str(uuid.uuid4())
    suffix = Path(file.filename or "upload.twb").suffix.lower()
    dest = Path(settings.upload_dir) / f"{file_id}{suffix}"
    dest.parent.mkdir(parents=True, exist_ok=True)

    with dest.open("wb") as out:
        shutil.copyfileobj(file.file, out)

    return file_id, str(dest), suffix.lstrip(".")


def cleanup_upload(file_id: str) -> None:
    upload_dir = Path(settings.upload_dir)
    for f in upload_dir.glob(f"{file_id}.*"):
        f.unlink(missing_ok=True)


def get_upload_path(file_id: str) -> str | None:
    upload_dir = Path(settings.upload_dir)
    for f in upload_dir.glob(f"{file_id}.*"):
        return str(f)
    return None
