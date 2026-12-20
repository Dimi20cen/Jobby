from datetime import UTC, datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, field_serializer, field_validator


ApplicationStatus = Literal["applied", "interviewing", "offered", "rejected"]
ApplicationSortField = Literal["created_at", "updated_at"]
SortOrder = Literal["asc", "desc"]


class ApplicationRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    company: str
    role: str
    location: str | None = None
    job_description: str | None = None
    notes: str | None = None
    url: str | None = None
    status: ApplicationStatus = "applied"

    @field_validator("company", "role")
    @classmethod
    def trim_and_validate_required_text(cls, text_value: str) -> str:
        trimmed_text_value = text_value.strip()
        if trimmed_text_value == "":
            raise ValueError("Field must not be empty")

        return trimmed_text_value


class ApplicationResponse(BaseModel):
    id: UUID
    company: str
    role: str
    status: ApplicationStatus
    location: str | None
    job_description: str | None
    notes: str | None
    url: str | None
    created_at: datetime
    updated_at: datetime

    @field_serializer("created_at", "updated_at")
    def serialize_timestamp(self, timestamp: datetime) -> str:
        utc_timestamp = timestamp.astimezone(UTC)
        return utc_timestamp.replace(microsecond=0).strftime("%Y-%m-%dT%H:%M:%SZ")




class CvSourceRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    markdown_content: str

    @field_validator("markdown_content")
    @classmethod
    def validate_markdown_content(cls, markdown_content: str) -> str:
        if markdown_content.strip() == "":
            raise ValueError("Field must not be empty")

        return markdown_content


class CvSourceCreateRequest(CvSourceRequest):
    slug: str

    @field_validator("slug")
    @classmethod
    def trim_and_validate_slug(cls, slug: str) -> str:
        trimmed_slug = slug.strip()
        if trimmed_slug == "":
            raise ValueError("Field must not be empty")

        return trimmed_slug


class CvSourceResponse(BaseModel):
    slug: str
    markdown_content: str


class CvSourceSummaryResponse(BaseModel):
    slug: str
    role: str
    filename: str
    updated_at: datetime

    @field_serializer("updated_at")
    def serialize_updated_at(self, timestamp: datetime) -> str:
        utc_timestamp = timestamp.astimezone(UTC)
        return utc_timestamp.replace(microsecond=0).strftime("%Y-%m-%dT%H:%M:%SZ")
