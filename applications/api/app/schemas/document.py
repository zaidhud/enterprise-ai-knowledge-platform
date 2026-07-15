from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field


class DocumentUploadResponse(BaseModel):
    """Information returned after successful document ingestion."""

    document_id: UUID
    original_filename: str
    stored_filename: str
    content_type: str
    extension: str
    size_bytes: int
    character_count: int
    word_count: int
    uploaded_at: datetime
    text_preview: str = Field(
        description="A shortened preview of the extracted document text."
    )
    status: str = "processed"