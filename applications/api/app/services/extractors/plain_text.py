from pathlib import Path

from app.services.extractors.base import (
    BaseTextExtractor,
    DocumentExtractionError,
)


class PlainTextExtractor(BaseTextExtractor):
    """Extract text from TXT and Markdown files."""

    supported_encodings = ("utf-8", "utf-8-sig", "cp1252")

    def extract(self, file_path: Path) -> str:
        text: str | None = None

        for encoding in self.supported_encodings:
            try:
                text = file_path.read_text(encoding=encoding)
                break
            except UnicodeDecodeError:
                continue
            except OSError as exc:
                raise DocumentExtractionError(
                    "The text document could not be opened."
                ) from exc

        if text is None:
            raise DocumentExtractionError(
                "The text document uses an unsupported character encoding."
            )

        text = text.strip()

        if not text:
            raise DocumentExtractionError(
                "No readable text was found in the document."
            )

        return text