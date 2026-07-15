from datetime import UTC, datetime

from fastapi import APIRouter, File, HTTPException, UploadFile, status

from app.core.config import get_settings
from app.schemas.document import DocumentUploadResponse
from app.services.document_extractor import (
    DocumentExtractionError,
    DocumentExtractorService,
    UnsupportedDocumentTypeError,
)
from app.services.document_storage import (
    DocumentStorageError,
    DocumentStorageService,
    DocumentValidationError,
)


router = APIRouter(prefix="/documents", tags=["Documents"])

settings = get_settings()

storage_service = DocumentStorageService(
    storage_path=settings.document_storage_path,
    allowed_extensions=settings.allowed_extensions,
    maximum_size_bytes=settings.maximum_upload_size_bytes,
)

extractor_service = DocumentExtractorService()


@router.post(
    "/upload",
    response_model=DocumentUploadResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Upload and process a knowledge document",
)
async def upload_document(
    file: UploadFile = File(
        ...,
        description="A PDF, DOCX, TXT, or Markdown document.",
    ),
) -> DocumentUploadResponse:
    """Validate, store, and extract text from a knowledge document."""

    try:
        stored_document = await storage_service.save(file)
    except DocumentValidationError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc
    except DocumentStorageError as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="The document could not be stored.",
        ) from exc

    try:
        extracted_text = extractor_service.extract(
            stored_document.file_path
        )
    except UnsupportedDocumentTypeError as exc:
        storage_service.delete(stored_document)

        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail=str(exc),
        ) from exc
    except DocumentExtractionError as exc:
        storage_service.delete(stored_document)

        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(exc),
        ) from exc

    words = extracted_text.split()
    preview_length = 500

    return DocumentUploadResponse(
        document_id=stored_document.document_id,
        original_filename=stored_document.original_filename,
        stored_filename=stored_document.stored_filename,
        content_type=stored_document.content_type,
        extension=stored_document.extension,
        size_bytes=stored_document.size_bytes,
        character_count=len(extracted_text),
        word_count=len(words),
        uploaded_at=datetime.now(UTC),
        text_preview=extracted_text[:preview_length],
    )