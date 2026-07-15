from pathlib import Path

from docx import Document
from docx.opc.exceptions import PackageNotFoundError

from app.services.extractors.base import (
    BaseTextExtractor,
    DocumentExtractionError,
)


class DocxTextExtractor(BaseTextExtractor):
    """Extract text from Microsoft Word DOCX documents."""

    def extract(self, file_path: Path) -> str:
        try:
            document = Document(file_path)
        except (PackageNotFoundError, OSError, ValueError) as exc:
            raise DocumentExtractionError(
                "The DOCX document could not be opened or is invalid."
            ) from exc

        sections: list[str] = []

        for paragraph in document.paragraphs:
            paragraph_text = paragraph.text.strip()

            if paragraph_text:
                sections.append(paragraph_text)

        for table in document.tables:
            for row in table.rows:
                cells = [
                    cell.text.strip()
                    for cell in row.cells
                    if cell.text.strip()
                ]

                if cells:
                    sections.append(" | ".join(cells))

        text = "\n\n".join(sections).strip()

        if not text:
            raise DocumentExtractionError(
                "No readable text was found in the DOCX document."
            )

        return text