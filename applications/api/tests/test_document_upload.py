from io import BytesIO
from pathlib import Path

import pytest
from docx import Document
from fastapi.testclient import TestClient

from app.api.routes.documents import storage_service
from app.main import app


client = TestClient(app)


@pytest.fixture(autouse=True)
def clean_document_storage() -> None:
    storage_path = storage_service.storage_path
    storage_path.mkdir(parents=True, exist_ok=True)

    for file_path in storage_path.iterdir():
        if file_path.is_file() and file_path.name != ".gitkeep":
            file_path.unlink()

    yield

    for file_path in storage_path.iterdir():
        if file_path.is_file() and file_path.name != ".gitkeep":
            file_path.unlink()


def test_upload_text_document() -> None:
    document_content = (
        b"Terraform allows infrastructure to be managed as code."
    )

    response = client.post(
        "/api/v1/documents/upload",
        files={
            "file": (
                "terraform-guide.txt",
                document_content,
                "text/plain",
            )
        },
    )

    body = response.json()

    assert response.status_code == 201
    assert body["original_filename"] == "terraform-guide.txt"
    assert body["extension"] == ".txt"
    assert body["size_bytes"] == len(document_content)
    assert body["word_count"] == 8
    assert "Terraform allows infrastructure" in body["text_preview"]
    assert body["status"] == "processed"

    stored_file = storage_service.storage_path / body["stored_filename"]

    assert stored_file.exists()


def test_upload_markdown_document() -> None:
    document_content = b"# Platform Guide\n\nUse health checks."

    response = client.post(
        "/api/v1/documents/upload",
        files={
            "file": (
                "platform-guide.md",
                document_content,
                "text/markdown",
            )
        },
    )

    assert response.status_code == 201
    assert response.json()["extension"] == ".md"
    assert "Platform Guide" in response.json()["text_preview"]


def test_upload_docx_document() -> None:
    document_stream = BytesIO()
    document = Document()
    document.add_heading("Security Policy", level=1)
    document.add_paragraph(
        "All production services must use least-privilege access."
    )
    document.save(document_stream)
    document_stream.seek(0)

    response = client.post(
        "/api/v1/documents/upload",
        files={
            "file": (
                "security-policy.docx",
                document_stream.getvalue(),
                (
                    "application/vnd.openxmlformats-officedocument."
                    "wordprocessingml.document"
                ),
            )
        },
    )

    assert response.status_code == 201
    assert response.json()["extension"] == ".docx"
    assert "least-privilege access" in response.json()["text_preview"]


def test_reject_unsupported_document_type() -> None:
    response = client.post(
        "/api/v1/documents/upload",
        files={
            "file": (
                "malware.exe",
                b"not a permitted document",
                "application/octet-stream",
            )
        },
    )

    assert response.status_code == 400
    assert "Unsupported document type" in response.json()["detail"]


def test_reject_empty_document() -> None:
    response = client.post(
        "/api/v1/documents/upload",
        files={
            "file": (
                "empty.txt",
                b"",
                "text/plain",
            )
        },
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "The uploaded document is empty."


def test_reject_unreadable_text_document() -> None:
    response = client.post(
        "/api/v1/documents/upload",
        files={
            "file": (
                "invalid.txt",
                bytes([0x81, 0x8D, 0x8F, 0x90]),
                "text/plain",
            )
        },
    )

    assert response.status_code == 422
    assert "unsupported character encoding" in response.json()["detail"]


def test_original_filename_cannot_control_storage_path() -> None:
    response = client.post(
        "/api/v1/documents/upload",
        files={
            "file": (
                "../../dangerous.txt",
                b"Safe document content.",
                "text/plain",
            )
        },
    )

    body = response.json()

    assert response.status_code == 201
    assert body["original_filename"] == "dangerous.txt"

    stored_path = (
        storage_service.storage_path / body["stored_filename"]
    ).resolve()

    assert storage_service.storage_path in stored_path.parents
    assert Path(body["stored_filename"]).name == body["stored_filename"]