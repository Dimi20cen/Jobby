from functools import lru_cache
from typing import Any
from uuid import UUID

from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy import delete, select
from sqlalchemy import event
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from jobby.models import Application


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "sqlite+aiosqlite:///data/jobby.sqlite3"
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"
    jobby_cv_storage_dir: str = "jobby/cv_generation"

    @property
    def cors_origin_list(self) -> list[str]:
        return [
            cors_origin.strip()
            for cors_origin in self.cors_origins.split(",")
            if cors_origin.strip() != ""
        ]


@lru_cache
def get_settings() -> Settings:
    return Settings()


class DuplicateApplicationUrlError(Exception):
    pass


class ApplicationsRepository:
    def __init__(self, session_factory: async_sessionmaker[AsyncSession]) -> None:
        self.session_factory = session_factory

    async def list_applications(
        self,
        *,
        status: str | None,
        url: str | None,
        sort: str,
        order: str,
    ) -> list[dict[str, Any]]:
        sort_column = self._get_sort_column(sort)
        ordered_sort_column = sort_column.asc() if order == "asc" else sort_column.desc()
        ordered_id_column = Application.id.asc() if order == "asc" else Application.id.desc()

        statement = select(Application)
        if status is not None:
            statement = statement.where(Application.status == status)

        if url is not None:
            statement = statement.where(Application.url == url)

        statement = statement.order_by(ordered_sort_column, ordered_id_column)

        async with self.session_factory() as session:
            result = await session.execute(statement)
            applications = result.scalars().all()

        return [self._application_to_dict(application) for application in applications]

    async def create_application(self, application_values: dict[str, Any]) -> dict[str, Any]:
        application = Application(**application_values)

        try:
            async with self.session_factory() as session:
                session.add(application)
                await session.commit()
                await session.refresh(application)
                return self._application_to_dict(application)
        except IntegrityError as integrity_error:
            if self._is_duplicate_application_url_error(integrity_error):
                raise DuplicateApplicationUrlError from integrity_error

            raise

    async def get_application(self, application_id: UUID) -> dict[str, Any] | None:
        async with self.session_factory() as session:
            application = await session.get(Application, application_id)

        if application is None:
            return None

        return self._application_to_dict(application)

    async def update_application(
        self,
        *,
        application_id: UUID,
        application_values: dict[str, Any],
    ) -> dict[str, Any] | None:
        try:
            async with self.session_factory() as session:
                application = await session.get(Application, application_id)
                if application is None:
                    return None

                application.company = application_values["company"]
                application.role = application_values["role"]
                application.status = application_values["status"]
                application.location = application_values["location"]
                application.job_description = application_values["job_description"]
                application.notes = application_values["notes"]
                application.url = application_values["url"]

                await session.commit()
                await session.refresh(application)
                return self._application_to_dict(application)
        except IntegrityError as integrity_error:
            if self._is_duplicate_application_url_error(integrity_error):
                raise DuplicateApplicationUrlError from integrity_error

            raise

    async def delete_application(self, application_id: UUID) -> bool:
        statement = delete(Application).where(Application.id == application_id)

        async with self.session_factory() as session:
            result = await session.execute(statement)
            await session.commit()

        return result.rowcount == 1

    def _get_sort_column(self, sort: str):
        if sort == "updated_at":
            return Application.updated_at
        return Application.created_at

    def _application_to_dict(self, application: Application) -> dict[str, Any]:
        return {
            "id": application.id,
            "company": application.company,
            "role": application.role,
            "status": application.status,
            "location": application.location,
            "job_description": application.job_description,
            "notes": application.notes,
            "url": application.url,
            "created_at": application.created_at,
            "updated_at": application.updated_at,
        }

    def _is_duplicate_application_url_error(self, integrity_error: IntegrityError) -> bool:
        original_error = integrity_error.orig
        return "UNIQUE constraint failed: applications.url" in str(original_error)


@lru_cache
def create_applications_repository() -> ApplicationsRepository:
    settings = get_settings()
    database_engine = create_async_engine(settings.database_url)

    if database_engine.dialect.name == "sqlite":
        # SQLite ignores foreign keys (and ON DELETE CASCADE) unless enabled per connection.
        @event.listens_for(database_engine.sync_engine, "connect")
        def enable_sqlite_foreign_keys(dbapi_connection, _record) -> None:
            cursor = dbapi_connection.cursor()
            cursor.execute("PRAGMA foreign_keys=ON")
            cursor.close()

    session_factory = async_sessionmaker(database_engine, expire_on_commit=False)
    return ApplicationsRepository(session_factory)
