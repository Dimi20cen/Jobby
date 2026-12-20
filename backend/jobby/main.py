from collections.abc import Callable
from pathlib import Path
from typing import Annotated
from uuid import UUID, uuid4

import structlog
from fastapi import Depends, FastAPI, HTTPException, Query, Request, Response, status
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.base import BaseHTTPMiddleware

from jobby.cv_generation import (
    CvSourceAlreadyExistsError,
    CvSourceLibrary,
    InvalidCvSourceSlugError,
    MissingCvSourceError,
)
from jobby.database import (
    ApplicationsRepository,
    DuplicateApplicationUrlError,
    create_applications_repository,
    get_settings,
)
from jobby.schemas import (
    ApplicationRequest,
    ApplicationResponse,
    ApplicationSortField,
    ApplicationStatus,
    CvSourceCreateRequest,
    CvSourceRequest,
    CvSourceResponse,
    CvSourceSummaryResponse,
    SortOrder,
)


APPLICATION_NOT_FOUND_DETAIL = "Application not found"
APPLICATION_URL_ALREADY_EXISTS_DETAIL = "Application URL already exists"
CV_SOURCE_ALREADY_EXISTS_DETAIL = "CV source already exists"
CV_SOURCE_NOT_FOUND_DETAIL = "CV source not found"
INVALID_CV_SOURCE_SLUG_DETAIL = "Invalid CV source slug"
BACKEND_ROOT = Path(__file__).resolve().parents[1]


logger = structlog.get_logger()
settings = get_settings()
app = FastAPI(title="jobby")
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class RequestIdMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        request_id = request.headers.get("X-Request-ID", str(uuid4()))
        request.state.request_id = request_id
        logger.info("request.started", request_id=request_id, endpoint=request.url.path)
        response = await call_next(request)
        response.headers["X-Request-ID"] = request_id
        logger.info(
            "request.finished",
            request_id=request_id,
            endpoint=request.url.path,
            status_code=response.status_code,
        )
        return response


app.add_middleware(RequestIdMiddleware)


def get_applications_repository() -> ApplicationsRepository:
    return create_applications_repository()


def get_cv_source_library() -> CvSourceLibrary:
    settings = get_settings()
    return CvSourceLibrary(storage_root=BACKEND_ROOT / settings.jobby_cv_storage_dir)


@app.get("/health")
def health():
    return {"status": "ok", "service": "jobby"}


@app.get("/applications", response_model=list[ApplicationResponse])
async def list_applications(
    applications_repository: Annotated[ApplicationsRepository, Depends(get_applications_repository)],
    status_filter: Annotated[ApplicationStatus | None, Query(alias="status")] = None,
    url: str | None = None,
    sort: ApplicationSortField = "created_at",
    order: SortOrder = "desc",
):
    return await applications_repository.list_applications(
        status=status_filter,
        url=url,
        sort=sort,
        order=order,
    )


@app.post(
    "/applications",
    response_model=ApplicationResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_application(
    application_request: ApplicationRequest,
    applications_repository: Annotated[ApplicationsRepository, Depends(get_applications_repository)],
):
    try:
        return await applications_repository.create_application(application_request.model_dump())
    except DuplicateApplicationUrlError as duplicate_url_error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=APPLICATION_URL_ALREADY_EXISTS_DETAIL,
        ) from duplicate_url_error


@app.get("/applications/{application_id}", response_model=ApplicationResponse)
async def get_application(
    application_id: UUID,
    applications_repository: Annotated[ApplicationsRepository, Depends(get_applications_repository)],
):
    application = await applications_repository.get_application(application_id)
    if application is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=APPLICATION_NOT_FOUND_DETAIL,
        )

    return application


@app.put("/applications/{application_id}", response_model=ApplicationResponse)
async def update_application(
    application_id: UUID,
    application_request: ApplicationRequest,
    applications_repository: Annotated[ApplicationsRepository, Depends(get_applications_repository)],
):
    try:
        application = await applications_repository.update_application(
            application_id=application_id,
            application_values=application_request.model_dump(),
        )
    except DuplicateApplicationUrlError as duplicate_url_error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=APPLICATION_URL_ALREADY_EXISTS_DETAIL,
        ) from duplicate_url_error

    if application is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=APPLICATION_NOT_FOUND_DETAIL,
        )

    return application


@app.delete("/applications/{application_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_application(
    application_id: UUID,
    applications_repository: Annotated[ApplicationsRepository, Depends(get_applications_repository)],
):
    application_was_deleted = await applications_repository.delete_application(application_id)
    if not application_was_deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=APPLICATION_NOT_FOUND_DETAIL,
        )

    return Response(status_code=status.HTTP_204_NO_CONTENT)


@app.get("/cv-sources", response_model=list[CvSourceSummaryResponse])
async def list_cv_sources(
    cv_source_library: Annotated[CvSourceLibrary, Depends(get_cv_source_library)],
):
    return cv_source_library.list_cv_sources()


@app.post(
    "/cv-sources",
    response_model=CvSourceResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_cv_source(
    cv_source_create_request: CvSourceCreateRequest,
    cv_source_library: Annotated[CvSourceLibrary, Depends(get_cv_source_library)],
):
    try:
        return cv_source_library.create_cv_source(
            slug=cv_source_create_request.slug,
            markdown_content=cv_source_create_request.markdown_content,
        )
    except InvalidCvSourceSlugError as invalid_cv_source_slug_error:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail=INVALID_CV_SOURCE_SLUG_DETAIL,
        ) from invalid_cv_source_slug_error
    except CvSourceAlreadyExistsError as cv_source_already_exists_error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=CV_SOURCE_ALREADY_EXISTS_DETAIL,
        ) from cv_source_already_exists_error


@app.get("/cv-sources/{slug}", response_model=CvSourceResponse)
async def get_cv_source(
    slug: str,
    cv_source_library: Annotated[CvSourceLibrary, Depends(get_cv_source_library)],
):
    try:
        return cv_source_library.get_cv_source(slug)
    except InvalidCvSourceSlugError as invalid_cv_source_slug_error:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail=INVALID_CV_SOURCE_SLUG_DETAIL,
        ) from invalid_cv_source_slug_error
    except MissingCvSourceError as missing_cv_source_error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=CV_SOURCE_NOT_FOUND_DETAIL,
        ) from missing_cv_source_error


@app.put("/cv-sources/{slug}", response_model=CvSourceResponse)
async def update_cv_source(
    slug: str,
    cv_source_request: CvSourceRequest,
    cv_source_library: Annotated[CvSourceLibrary, Depends(get_cv_source_library)],
):
    try:
        return cv_source_library.update_cv_source(
            slug=slug,
            markdown_content=cv_source_request.markdown_content,
        )
    except InvalidCvSourceSlugError as invalid_cv_source_slug_error:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail=INVALID_CV_SOURCE_SLUG_DETAIL,
        ) from invalid_cv_source_slug_error
    except MissingCvSourceError as missing_cv_source_error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=CV_SOURCE_NOT_FOUND_DETAIL,
        ) from missing_cv_source_error


@app.delete("/cv-sources/{slug}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_cv_source(
    slug: str,
    cv_source_library: Annotated[CvSourceLibrary, Depends(get_cv_source_library)],
):
    try:
        cv_source_library.delete_cv_source(slug)
    except InvalidCvSourceSlugError as invalid_cv_source_slug_error:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail=INVALID_CV_SOURCE_SLUG_DETAIL,
        ) from invalid_cv_source_slug_error
    except MissingCvSourceError as missing_cv_source_error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=CV_SOURCE_NOT_FOUND_DETAIL,
        ) from missing_cv_source_error

    return Response(status_code=status.HTTP_204_NO_CONTENT)


@app.get("/cv-sources/{slug}/download.pdf")
async def download_cv_source_pdf(
    slug: str,
    cv_source_library: Annotated[CvSourceLibrary, Depends(get_cv_source_library)],
):
    try:
        generated_cv_download = cv_source_library.generate_pdf_download(slug)
    except InvalidCvSourceSlugError as invalid_cv_source_slug_error:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail=INVALID_CV_SOURCE_SLUG_DETAIL,
        ) from invalid_cv_source_slug_error
    except MissingCvSourceError as missing_cv_source_error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=CV_SOURCE_NOT_FOUND_DETAIL,
        ) from missing_cv_source_error

    return Response(
        content=generated_cv_download.pdf_content,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f'attachment; filename="{generated_cv_download.filename}"',
            "X-CV-Page-Count": str(generated_cv_download.page_count),
        },
    )
