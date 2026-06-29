from fastapi import APIRouter, File, UploadFile

from app.schemas.document import DocumentUploadResponse
from app.services.document_service import DocumentService

router = APIRouter()

document_service = DocumentService()


@router.post(
    "/upload",
    response_model=DocumentUploadResponse
)
async def upload_document(
    file: UploadFile = File(...)
):

    filename = await document_service.upload_pdf(file)

    return DocumentUploadResponse(
        filename=filename,
        message="PDF uploaded successfully."
    )