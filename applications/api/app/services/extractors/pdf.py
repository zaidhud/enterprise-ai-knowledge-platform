from pathlib import Path

from pypdf import PdfReader
from pypdf.errors import PdfReadError

from app.services.extractors.base import (
    BaseTextExtractor,
    DocumentExtractionError,
)


class PdfTextExtractor(BaseTextExtractor):
    """Extract text from digitally generated PDF documents."""

    def extract(self, file_path: Path) -> str:
        try:
            reader = PdfReader(file_path)
        except (PdfReadError, OSError, ValueError) as exc:
            raise DocumentExtractionError(
                "The PDF could not be opened or is invalid."
            ) from exc

        if reader.is_encrypted:
            try:
                decryption_result = reader.decrypt("")
            except Exception as exc:
                raise DocumentExtractionError(
                    "Encrypted PDF documents are not currently supported."
                ) from exc

            if decryption_result == 0:
                raise DocumentExtractionError(
                    "Encrypted PDF documents are not currently supported."
                )

        extracted_pages: list[str] = []

        try:
            for page in reader.pages:
                page_text = page.extract_text() or ""

                if page_text.strip():
                    extracted_pages.append(page_text.strip())
        except Exception as exc:
            raise DocumentExtractionError(
                "Text extraction from the PDF failed."
            ) from exc

        text = "\n\n".join(extracted_pages).strip()

        if not text:
            raise DocumentExtractionError(
                "No readable text was found in the PDF. "
                "The document may be scanned and require OCR."
            )

        return text