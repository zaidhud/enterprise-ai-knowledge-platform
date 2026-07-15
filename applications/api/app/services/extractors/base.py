from abc import ABC, abstractmethod
from pathlib import Path


class DocumentExtractionError(Exception):
    """Raised when text cannot be extracted from a document."""


class BaseTextExtractor(ABC):
    """Interface implemented by each document text extractor."""

    @abstractmethod
    def extract(self, file_path: Path) -> str:
        """Extract and return text from a document."""