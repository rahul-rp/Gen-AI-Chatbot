from pathlib import Path
import shutil

from fastapi import HTTPException, UploadFile

from app.core.config import settings
from app.utils.file_utils import create_directory
from app.services.index_service import IndexService


class DocumentService:

    ALLOWED_EXTENSIONS = {".pdf"}

    def __init__(self):
        self.index_service = IndexService()

    async def upload_pdf(self, file: UploadFile) -> str:

        extension = Path(file.filename).suffix.lower()

        if extension not in DocumentService.ALLOWED_EXTENSIONS:
            raise HTTPException(
                status_code=400,
                detail="Only PDF files are allowed."
            )

        create_directory(settings.PDF_UPLOAD_PATH)

        destination = Path(settings.PDF_UPLOAD_PATH) / file.filename

        with destination.open("wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        # Chunk, embed, and store the PDF in ChromaDB immediately after upload
        # so it is searchable in subsequent chat queries.
        self.index_service.index_pdf(str(destination))

        return file.filename