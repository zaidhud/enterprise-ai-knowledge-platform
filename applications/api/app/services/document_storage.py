import hashlib
from dataclasses import dataclass
from pathlib import Path
from uuid import UUID, uuid4

from fastapi import UploadFile


class DocumentValidationError(Exception):
    """Raised when an uploaded document fails validation."""


class DocumentStorageError(Exception):
    """Raised when an uploaded document cannot be stored."""


@dataclass(frozen=True)
class StoredDocument:
    """Metadata describing a safely stored document."""

    document_id: UUID
    original_filename: str
    stored_filename: str
    file_path: Path
    extension: str
    content_type: str
    size_bytes: int
    checksum_sha256: str


class DocumentStorageService:
    """Validate and persist uploaded documents safely."""

    read_chunk_size = 1024 * 1024

    def __init__(
        self,
        storage_path: Path,
        allowed_extensions: set[str],
        maximum_size_bytes: int,
    ) -> None:
        self.storage_path = storage_path.resolve()
        self.allowed_extensions = allowed_extensions
        self.maximum_size_bytes = maximum_size_bytes

        self.storage_path.mkdir(parents=True, exist_ok=True)

    async def save(self, upload: UploadFile) -> StoredDocument:
        original_filename = Path(upload.filename or "").name.strip()

        if not original_filename:
            raise DocumentValidationError(
                "The uploaded document must have a filename."
            )

        extension = Path(original_filename).suffix.lower()

        if extension not in self.allowed_extensions:
            allowed = ", ".join(sorted(self.allowed_extensions))

            raise DocumentValidationError(
                f"Unsupported document type '{extension or 'unknown'}'. "
                f"Allowed types: {allowed}."
            )

        document_id = uuid4()
        stored_filename = f"{document_id}{extension}"
        file_path = (self.storage_path / stored_filename).resolve()

        if self.storage_path not in file_path.parents:
            raise DocumentStorageError(
                "The generated storage path is invalid."
            )

        size_bytes = 0
        checksum = hashlib.sha256()

        try:
            with file_path.open("wb") as destination:
                while chunk := await upload.read(self.read_chunk_size):
                    size_bytes += len(chunk)

                    if size_bytes > self.maximum_size_bytes:
                        raise DocumentValidationError(
                            "The uploaded document exceeds the maximum "
                            "permitted size."
                        )

                    checksum.update(chunk)
                    destination.write(chunk)
        except DocumentValidationError:
            file_path.unlink(missing_ok=True)
            raise
        except OSError as exc:
            file_path.unlink(missing_ok=True)

            raise DocumentStorageError(
                "The document could not be written to storage."
            ) from exc
        finally:
            await upload.close()

        if size_bytes == 0:
            file_path.unlink(missing_ok=True)

            raise DocumentValidationError(
                "The uploaded document is empty."
            )

        return StoredDocument(
            document_id=document_id,
            original_filename=original_filename,
            stored_filename=stored_filename,
            file_path=file_path,
            extension=extension,
            content_type=upload.content_type or "application/octet-stream",
            size_bytes=size_bytes,
            checksum_sha256=checksum.hexdigest(),
        )

    def delete(self, stored_document: StoredDocument) -> None:
        """Delete a stored document after failed processing."""

        stored_document.file_path.unlink(missing_ok=True)