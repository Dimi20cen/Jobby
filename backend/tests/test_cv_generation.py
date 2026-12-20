import os
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

os.environ.setdefault(
    "DATABASE_URL",
    "sqlite+aiosqlite:///:memory:",
)

from jobby.cv_generation import CvSourceLibrary
from jobby.cv_generation.export import export_pdf
from jobby.main import app, get_cv_source_library


@pytest.fixture
def cv_test_client(tmp_path: Path):
    storage_root = tmp_path / "storage" / "cv"
    (storage_root / "content").mkdir(parents=True)
    (storage_root / "profiles").mkdir(parents=True)
    (storage_root / "templates" / "classic").mkdir(parents=True)
    (storage_root / "profiles" / "dimitrios_international.json").write_text(
        """
        {
          "name": "Dimitrios Mylonas",
          "template": "classic",
          "contact_order": ["email"],
          "theme": { "accent_color": "#63649e" },
          "contact": { "email": "dim@example.com" }
        }
        """,
    )
    (storage_root / "templates" / "classic" / "template.css").write_text(
        """
        @page { size: A4; margin: 1cm; }
        body { font-family: sans-serif; }
        .page { width: auto; margin: 0; }
        """,
    )

    app.dependency_overrides[get_cv_source_library] = lambda: CvSourceLibrary(
        storage_root=storage_root,
    )
    with TestClient(app) as client:
        yield client

    app.dependency_overrides.clear()


def example_markdown_content(role: str = "AI Engineer") -> str:
    return f"""---
role: {role}
---

## Experience

### Example Project

- Built useful things.
"""


def markdown_content_with_plain_skills_bullet() -> str:
    return """---
role: AI Engineer
---

## Skills

- Python
- **Backend:** FastAPI, PostgreSQL
"""


def test_export_pdf_writes_pdf_and_returns_page_count(tmp_path: Path) -> None:
    html_path = tmp_path / "cv.html"
    pdf_path = tmp_path / "cv.pdf"
    html_path.write_text(
        """
        <!doctype html>
        <html>
          <head>
            <style>
              @page { size: A4; margin: 1cm; }
              body { font-family: sans-serif; }
            </style>
          </head>
          <body>
            <h1>Dimitrios Mylonas</h1>
            <p>AI Engineer</p>
          </body>
        </html>
        """,
    )

    page_count = export_pdf(html_path, pdf_path)

    assert page_count == 1
    assert pdf_path.read_bytes().startswith(b"%PDF")


def test_cv_source_crud_uses_markdown_files(cv_test_client: TestClient) -> None:
    create_response = cv_test_client.post(
        "/cv-sources",
        json={
            "slug": "ai_engineer",
            "markdown_content": example_markdown_content(),
        },
    )

    assert create_response.status_code == 201
    assert create_response.json()["slug"] == "ai_engineer"
    cv_source_summaries = cv_test_client.get("/cv-sources").json()
    assert cv_source_summaries[0]["slug"] == "ai_engineer"
    assert cv_source_summaries[0]["role"] == "AI Engineer"
    assert cv_source_summaries[0]["filename"] == "ai-engineer.pdf"
    assert cv_source_summaries[0]["updated_at"].endswith("Z")

    update_response = cv_test_client.put(
        "/cv-sources/ai_engineer",
        json={"markdown_content": example_markdown_content("ML Engineer")},
    )

    assert update_response.status_code == 200
    assert "ML Engineer" in cv_test_client.get("/cv-sources/ai_engineer").json()["markdown_content"]

    delete_response = cv_test_client.delete("/cv-sources/ai_engineer")

    assert delete_response.status_code == 204
    assert cv_test_client.get("/cv-sources").json() == []


def test_create_cv_source_rejects_duplicate_slug(cv_test_client: TestClient) -> None:
    request_body = {
        "slug": "ai_engineer",
        "markdown_content": example_markdown_content(),
    }
    cv_test_client.post("/cv-sources", json=request_body)

    response = cv_test_client.post("/cv-sources", json=request_body)

    assert response.status_code == 409
    assert response.json() == {"detail": "CV source already exists"}


def test_cv_source_routes_reject_invalid_slug(cv_test_client: TestClient) -> None:
    response = cv_test_client.post(
        "/cv-sources",
        json={
            "slug": "../bad",
            "markdown_content": example_markdown_content(),
        },
    )

    assert response.status_code == 422
    assert response.json() == {"detail": "Invalid CV source slug"}


def test_download_cv_source_pdf_generates_pdf_without_storing_output(
    cv_test_client: TestClient,
) -> None:
    cv_test_client.post(
        "/cv-sources",
        json={
            "slug": "ai_engineer",
            "markdown_content": example_markdown_content(),
        },
    )

    response = cv_test_client.get("/cv-sources/ai_engineer/download.pdf")

    assert response.status_code == 200
    assert response.content.startswith(b"%PDF")
    assert response.headers["content-disposition"] == 'attachment; filename="ai-engineer.pdf"'
    assert response.headers["x-cv-page-count"] == "1"


def test_download_cv_source_pdf_accepts_plain_skills_bullets(
    cv_test_client: TestClient,
) -> None:
    cv_test_client.post(
        "/cv-sources",
        json={
            "slug": "ai_engineer",
            "markdown_content": markdown_content_with_plain_skills_bullet(),
        },
    )

    response = cv_test_client.get("/cv-sources/ai_engineer/download.pdf")

    assert response.status_code == 200
    assert response.content.startswith(b"%PDF")


def test_download_cv_source_pdf_returns_404_for_missing_source(
    cv_test_client: TestClient,
) -> None:
    response = cv_test_client.get("/cv-sources/missing/download.pdf")

    assert response.status_code == 404
    assert response.json() == {"detail": "CV source not found"}
