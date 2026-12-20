import os
from datetime import UTC, date, datetime, timedelta
from typing import Any
from uuid import UUID, uuid4

import pytest
from fastapi.testclient import TestClient

os.environ.setdefault(
    "DATABASE_URL",
    "sqlite+aiosqlite:///:memory:",
)

from jobby.database import DuplicateApplicationUrlError
from jobby.main import app, get_applications_repository


def create_application_request(**overrides: Any) -> dict[str, Any]:
    application_request = {
        "company": "Acme",
        "role": "Engineer",
        "status": "applied",
        "location": None,
        "job_description": "",
        "notes": "",
        "url": None,
    }
    application_request.update(overrides)
    return application_request


class FakeApplicationsRepository:
    def __init__(self) -> None:
        self.applications_by_id: dict[UUID, dict[str, Any]] = {}
        self.current_timestamp = datetime(2026, 1, 1, 12, 0, tzinfo=UTC)

    async def list_applications(
        self,
        *,
        status: str | None,
        url: str | None,
        sort: str,
        order: str,
    ) -> list[dict[str, Any]]:
        matching_applications = list(self.applications_by_id.values())
        if status is not None:
            matching_applications = [
                application for application in matching_applications if application["status"] == status
            ]
        if url is not None:
            matching_applications = [
                application for application in matching_applications if application["url"] == url
            ]

        reverse_sort = order == "desc"
        return sorted(
            matching_applications,
            key=lambda application: (application[sort] or date.min, str(application["id"])),
            reverse=reverse_sort,
        )

    async def create_application(self, application_values: dict[str, Any]) -> dict[str, Any]:
        self._raise_for_duplicate_non_empty_url(
            url=application_values["url"],
            ignored_application_id=None,
        )
        application_id = uuid4()
        application = {
            "id": application_id,
            **application_values,
            "created_at": self.current_timestamp,
            "updated_at": self.current_timestamp,
        }
        self.applications_by_id[application_id] = application
        self.current_timestamp += timedelta(minutes=1)
        return application

    async def get_application(self, application_id: UUID) -> dict[str, Any] | None:
        return self.applications_by_id.get(application_id)

    async def update_application(
        self,
        *,
        application_id: UUID,
        application_values: dict[str, Any],
    ) -> dict[str, Any] | None:
        existing_application = self.applications_by_id.get(application_id)
        if existing_application is None:
            return None
        self._raise_for_duplicate_non_empty_url(
            url=application_values["url"],
            ignored_application_id=application_id,
        )
        updated_application = {
            **existing_application,
            **application_values,
            "updated_at": self.current_timestamp,
        }
        self.applications_by_id[application_id] = updated_application
        self.current_timestamp += timedelta(minutes=1)
        return updated_application

    async def delete_application(self, application_id: UUID) -> bool:
        if application_id not in self.applications_by_id:
            return False
        del self.applications_by_id[application_id]
        return True

    def _raise_for_duplicate_non_empty_url(
        self,
        *,
        url: str | None,
        ignored_application_id: UUID | None,
    ) -> None:
        if not url:
            return
        for application_id, application in self.applications_by_id.items():
            if application_id == ignored_application_id:
                continue
            if application["url"] == url:
                raise DuplicateApplicationUrlError


@pytest.fixture
def test_client():
    fake_applications_repository = FakeApplicationsRepository()
    app.dependency_overrides[get_applications_repository] = lambda: fake_applications_repository
    with TestClient(app) as client:
        client.fake_applications_repository = fake_applications_repository
        yield client
    app.dependency_overrides.clear()


def test_list_applications_returns_newest_first(test_client: TestClient) -> None:
    first_response = test_client.post("/applications", json=create_application_request(company="Acme"))
    second_response = test_client.post("/applications", json=create_application_request(company="Beta"))

    response = test_client.get("/applications")

    assert response.status_code == 200
    assert response.json() == [second_response.json(), first_response.json()]


def test_create_application_returns_uuid_application(test_client: TestClient) -> None:
    response = test_client.post(
        "/applications",
        json=create_application_request(
            company="OpenAI",
            role="AI Engineer",
            url="https://example.com/job",
        ),
    )

    response_body = response.json()
    assert response.status_code == 201
    assert UUID(response_body["id"])
    assert response_body["company"] == "OpenAI"
    assert response_body["role"] == "AI Engineer"
    assert response_body["url"] == "https://example.com/job"


def test_filter_applications_by_url(test_client: TestClient) -> None:
    matching_response = test_client.post(
        "/applications",
        json=create_application_request(company="Acme", url="https://example.com/job"),
    )
    test_client.post(
        "/applications",
        json=create_application_request(company="Beta", url="https://example.com/other"),
    )

    response = test_client.get("/applications?url=https://example.com/job")

    assert response.status_code == 200
    assert response.json() == [matching_response.json()]


def test_create_application_rejects_duplicate_non_empty_url(test_client: TestClient) -> None:
    application_request = create_application_request(url="https://example.com/job")
    test_client.post("/applications", json=application_request)

    response = test_client.post(
        "/applications",
        json=create_application_request(company="Beta", url="https://example.com/job"),
    )

    assert response.status_code == 409
    assert response.json() == {"detail": "Application URL already exists"}


def test_update_application_replaces_editable_fields(test_client: TestClient) -> None:
    create_response = test_client.post("/applications", json=create_application_request())
    application_id = create_response.json()["id"]

    response = test_client.put(
        f"/applications/{application_id}",
        json=create_application_request(
            company="Beta",
            role="Designer",
            status="interviewing",
            location="Remote",
            notes="Updated notes",
        ),
    )

    assert response.status_code == 200
    assert response.json()["company"] == "Beta"
    assert response.json()["role"] == "Designer"
    assert response.json()["status"] == "interviewing"
    assert response.json()["location"] == "Remote"
    assert response.json()["notes"] == "Updated notes"


def test_delete_application_removes_application(test_client: TestClient) -> None:
    create_response = test_client.post("/applications", json=create_application_request())
    application_id = create_response.json()["id"]

    delete_response = test_client.delete(f"/applications/{application_id}")
    get_response = test_client.get(f"/applications/{application_id}")

    assert delete_response.status_code == 204
    assert get_response.status_code == 404


def test_cors_allows_shell_frontend_origin(test_client: TestClient) -> None:
    response = test_client.options(
        "/applications",
        headers={
            "Origin": "http://localhost:5173",
            "Access-Control-Request-Method": "GET",
        },
    )

    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == "http://localhost:5173"


def test_request_id_header_is_returned(test_client: TestClient) -> None:
    response = test_client.get("/health", headers={"X-Request-ID": "test-request-id"})

    assert response.status_code == 200
    assert response.headers["X-Request-ID"] == "test-request-id"
