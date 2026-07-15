import re
from pathlib import Path

from app.services.extractors.base import (
    BaseTextExtractor,
    DocumentExtractionError,
)
from app.services.extractors.docx import DocxTextExtractor
from app.services.extractors.pdf import PdfTextExtractor
from app.services.extractors.plain_text import PlainTextExtractor


class UnsupportedDocumentTypeError(Exception):
    """Raised when no extractor exists for a document type."""


class DocumentExtractorService:
    """Select the correct extraction strategy for a document."""

    def __init__(self) -> None:
        plain_text_extractor = PlainTextExtractor()

        self.extractors: dict[str, BaseTextExtractor] = {
            ".pdf": PdfTextExtractor(),
            ".docx": DocxTextExtractor(),
            ".txt": plain_text_extractor,
            ".md": plain_text_extractor,
        }

    def extract(self, file_path: Path) -> str:
        extension = file_path.suffix.lower()
        extractor = self.extractors.get(extension)

        if extractor is None:
            raise UnsupportedDocumentTypeError(
                f"No text extractor exists for '{extension}'."
            )

        extracted_text = extractor.extract(file_path)

        return self._normalise_text(extracted_text)

    @staticmethod
    def _normalise_text(text: str) -> str:
        """Remove excessive whitespace while preserving paragraphs."""

        text = text.replace("\x00", "")
        text = re.sub(r"[ \t]+", " ", text)
        text = re.sub(r"\n[ \t]+", "\n", text)
        text = re.sub(r"\n{3,}", "\n\n", text)

        return text.strip()


__all__ = [
    "DocumentExtractionError",
    "DocumentExtractorService",
    "UnsupportedDocumentTypeError",
]