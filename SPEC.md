# Jobby Spec

- [Jobby Spec](#jobby-spec)
  - [Stack](#stack)
  - [Environment](#environment)
  - [Notes](#notes)
  - [Validation and Errors](#validation-and-errors)
  - [Endpoints](#endpoints)
    - [GET /applications](#get-applications)
    - [POST /applications](#post-applications)
    - [GET /applications/{id}](#get-applicationsid)
    - [PUT /applications/{id}](#put-applicationsid)
    - [DELETE /applications/{id}](#delete-applicationsid)
    - [GET /cv-sources](#get-cv-sources)
    - [POST /cv-sources](#post-cv-sources)
    - [GET /cv-sources/{slug}](#get-cv-sourcesslug)
    - [PUT /cv-sources/{slug}](#put-cv-sourcesslug)
    - [DELETE /cv-sources/{slug}](#delete-cv-sourcesslug)
    - [GET /cv-sources/{slug}/download.pdf](#get-cv-sourcesslugdownloadpdf)
  - [Applications Storage](#applications-storage)
  - [CV Source Storage](#cv-source-storage)
  - [CV Generation](#cv-generation)
  - [Chrome Extension Behavior](#chrome-extension-behavior)
  - [Testing](#testing)

## Stack

- **Backend:** Python, FastAPI, Pydantic, Uvicorn
- **Storage:** SQLite (`backend/data/jobby.sqlite3`)
- **ORM/Migrations:** SQLAlchemy (async), Alembic
- **Testing:** pytest, FastAPI TestClient

## Environment

Required:
```bash
DATABASE_URL=
```

Optional for CV generation:
```bash
JOBBY_CV_STORAGE_DIR=jobby/cv_generation
```

## Notes

- All timestamps are stored as UTC datetimes and returned in UTC ISO 8601 format (`YYYY-MM-DDTHH:MM:SSZ`).
- `updated_at` is set to the current time on every successful `PUT`.
- `PUT` performs full replacement. Any optional field omitted from the request body is set to `null`.
- On `POST`, optional fields omitted from the request body are stored and returned as `null`.
- `company` and `role` are trimmed before validation and storage. After trimming, they must not be empty.
- Optional string fields (`location`, `job_description`, `notes`, `url`) accept empty strings as valid values, stored as-is.
- Unknown request fields are rejected with `422 Unprocessable Entity`.
- Non-empty `url` values must be unique. `null` and empty-string URLs may appear on multiple applications.
- `GET /applications?url=...` returns all exact matches using the requested sort/order.
- CV generation is vendored from `~/Projects/cv-pipeline`. Jobby edits Markdown
  source files under `JOBBY_CV_STORAGE_DIR` and streams generated PDFs on demand.

## Validation and Errors

- All validation errors return FastAPI's default `422 Unprocessable Entity` response shape.
- All `404` responses return `{ "detail": "Application not found" }`.
- All duplicate non-empty URL conflicts return `{ "detail": "Application URL already exists" }`.

## Endpoints

### GET /applications

Description: Returns a list of applications, optionally filtered and sorted.

Query parameters:
- `status`: string, optional. One of `applied | interviewing | offered | rejected`. If omitted, return all statuses.
- `url`: string, optional. Exact match. Returns all applications with this exact `url`. Non-empty URL filters return at most one application because non-empty URLs are unique. Used by the Chrome extension to check if an application already exists for the current page.
- `sort`: string, optional. One of `created_at | updated_at`. Defaults to `created_at`.
- `order`: string, optional. One of `asc | desc`. Defaults to `desc`.

Response codes:
- `200 OK`
- `422 Unprocessable Entity`: invalid `status`, `sort`, or `order` value.

Response fields: array of application objects (see schema below).

---

### POST /applications

Description: Creates a new application.

Request body:
```json
{
    "company": "String",
    "role": "String",
    "location": "String | null",
    "job_description": "String | null",
    "notes": "String | null",
    "url": "String | null",
    "status": "applied | interviewing | offered | rejected"
}
```

Request fields:
- `company`: string, required. Trimmed before validation. Must not be empty after trimming.
- `role`: string, required. Trimmed before validation. Must not be empty after trimming.
- `location`: string, optional.
- `job_description`: string, optional.
- `notes`: string, optional.
- `url`: string, optional.
- `status`: string, optional. Defaults to `applied`. Must be one of the four valid statuses if provided.

Response codes:
- `201 Created`
- `409 Conflict`: another application already has this non-empty `url`.
- `422 Unprocessable Entity`: `company` is empty after trimming.
- `422 Unprocessable Entity`: `role` is empty after trimming.
- `422 Unprocessable Entity`: invalid `status`.
- `422 Unprocessable Entity`: request body contains unknown fields.

Response fields: the created application object (see schema below).

---

### GET /applications/{id}

Description: Returns a single application by id.

Response codes:
- `200 OK`
- `404 Not Found`: no application with this id.

Response fields: the application object (see schema below).

---

### PUT /applications/{id}

Description: Updates an existing application. Full replacement of editable fields — same shape as `POST /applications`. Any optional field omitted from the request body is set to `null`.

Request body: same as `POST /applications`.

Response codes:
- `200 OK`
- `404 Not Found`: no application with this id.
- `409 Conflict`: another application already has this non-empty `url`.
- `422 Unprocessable Entity`: `company` is empty after trimming.
- `422 Unprocessable Entity`: `role` is empty after trimming.
- `422 Unprocessable Entity`: invalid `status`.
- `422 Unprocessable Entity`: request body contains unknown fields.

Response fields: the updated application object (see schema below).

---

### DELETE /applications/{id}

Description: Deletes an application.

Response codes:
- `204 No Content`
- `404 Not Found`: no application with this id.

---

### GET /cv-sources

Description: Lists editable CV Markdown sources from file storage.

Response codes:
- `200 OK`

Response fields:
- `slug`: string, required. The filename stem under `jobby/cv_generation/content`.
- `role`: string, required. Parsed from Markdown frontmatter, or a title-cased slug fallback.
- `filename`: string, required. The generated PDF filename.
- `updated_at`: string, required. Markdown file mtime in UTC ISO 8601.

---

### POST /cv-sources

Description: Creates a new editable CV Markdown source file.

Request body:
```json
{
    "slug": "ai_engineer",
    "markdown_content": "---\nrole: AI Engineer\n---\n\n## Experience\n..."
}
```

Request fields:
- `slug`: string, required. Must match `^[a-z0-9][a-z0-9_-]*$`.
- `markdown_content`: string, required. Must not be empty after trimming.

Response codes:
- `201 Created`
- `409 Conflict`: a CV source already exists for this slug.
- `422 Unprocessable Entity`: invalid slug, empty `markdown_content`, or unknown request fields.

Response fields:
- `slug`: string, required.
- `markdown_content`: string, required.

---

### GET /cv-sources/{slug}

Description: Returns one editable CV Markdown source.

Response codes:
- `200 OK`
- `404 Not Found`: no CV source with this slug.
- `422 Unprocessable Entity`: invalid slug.

Response fields:
- `slug`: string, required.
- `markdown_content`: string, required.

---

### PUT /cv-sources/{slug}

Description: Replaces one editable CV Markdown source.

Request body:
```json
{
    "markdown_content": "---\nrole: AI Engineer\n---\n\n## Experience\n..."
}
```

Response codes:
- `200 OK`
- `404 Not Found`: no CV source with this slug.
- `422 Unprocessable Entity`: invalid slug, empty `markdown_content`, or unknown request fields.

Response fields:
- `slug`: string, required.
- `markdown_content`: string, required.

---

### DELETE /cv-sources/{slug}

Description: Deletes one editable CV Markdown source file.

Response codes:
- `204 No Content`
- `404 Not Found`: no CV source with this slug.
- `422 Unprocessable Entity`: invalid slug.

---

### GET /cv-sources/{slug}/download.pdf

Description: Generates a PDF from a CV Markdown source and returns it as the
response body. Jobby does not store generated HTML or PDF files for this
operation.

Response codes:
- `200 OK`
- `404 Not Found`: no CV source with this slug.
- `422 Unprocessable Entity`: invalid slug.

Response headers:
- `Content-Disposition`: attachment filename.
- `X-CV-Page-Count`: page count reported by WeasyPrint.

## Applications Storage

```sql
CREATE TABLE jobby.applications (
    id UUID PRIMARY KEY,
    company TEXT NOT NULL,
    role TEXT NOT NULL,
    status TEXT NOT NULL CHECK (status IN ('applied', 'interviewing', 'offered', 'rejected')) DEFAULT 'applied',
    location TEXT,
    job_description TEXT,
    notes TEXT,
    url TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE UNIQUE INDEX applications_non_empty_url_unique
    ON jobby.applications (url)
    WHERE url IS NOT NULL AND url <> '';
```

Application object shape (returned by all endpoints):
- `id`: UUID string, required.
- `company`: string, required.
- `role`: string, required.
- `status`: string, required.
- `location`: string or null.
- `job_description`: string or null.
- `notes`: string or null.
- `url`: string or null.
- `created_at`: string, required.
- `updated_at`: string, required.

## CV Source Storage

CVs are file-backed, not Postgres-backed.

```text
backend/jobby/cv_generation/
  config.py
  export.py
  parser.py
  render.py
  service.py
  templates/
    classic/template.css
  content/
    ai_engineer.md
  profiles/
    dimitrios_international.json
  assets/
    cv_img.jpeg
```

Notes:
- Python files and `templates/` are tracked.
- `content/`, `profiles/`, and `assets/` contain personal local data and are
  gitignored.
- The API only creates, edits, and deletes Markdown files under `content/`.
- Profiles, templates, and assets are filesystem configuration, not editable
  through the first API.
- Generated HTML/PDF files are temporary request artifacts and are not stored
  by default.

## CV Generation

Generation rules:
- Markdown content comes from `jobby/cv_generation/content/{slug}.md`.
- Profile data comes from
  `jobby/cv_generation/profiles/dimitrios_international.json`.
- Template CSS comes from `jobby/cv_generation/templates/{template}/template.css`.
- PDF generation renders Markdown to HTML in a temporary directory, exports
  with WeasyPrint, then retries once in compact mode if the first PDF exceeds
  one page.
- WeasyPrint needs Pango/HarfBuzz runtime libraries. Install them with your package manager.
- The generated PDF is streamed to the client and not persisted.

## Chrome Extension Behavior

The extension is not a separate API surface — it's a client of the endpoints above. Documented here for context only.

On loading a job page:
1. Extension calls `GET /applications?url=<current_page_url>`.
2. If one or more matches found → populate the popup form with the first matching application's data. Show "Update Job" and "Generate Letter" (generation out of scope for this spec).
3. If no match found → populate the popup form with data scraped from the page. Show "Save to Jobby" (`POST /applications`).

"Rescan Page" re-runs page extraction and repopulates the form client-side. Does not call the backend.

"Update Job" calls `PUT /applications/{id}` with the current form values.

## Testing

Tests use `pytest` and FastAPI's `TestClient`. Database interactions use a test database or transaction rollback per test.

**GET /applications**
- `200`: returns all applications.
- `200`: `?status=applied` returns only applied applications.
- `200`: `?url=...` returns all exact matches.
- `200`: `?url=...` returns empty list when no match.
- `200`: `?sort=created_at&order=asc` returns oldest first.
- `200`: `?sort=created_at&order=desc` returns newest first.
- `200`: `?sort=updated_at&order=asc` returns least recently updated first.
- `200`: `?sort=updated_at&order=desc` returns most recently updated first.
- `422`: invalid `status`, `sort`, or `order`.

**POST /applications**
- `201`: valid data, defaults `status` to `applied`.
- `201`: stores and returns `location`, `job_description`, `notes`, and `url`.
- `201`: omitted optional fields are returned as `null`.
- `201`: accepts empty optional strings and stores them as empty strings.
- `201`: `company`/`role` with surrounding whitespace are trimmed before storage.
- `409`: duplicate non-empty `url`, body is `{ "detail": "Application URL already exists" }`.
- `201`: allows duplicate `null` and empty-string `url` values.
- `422`: `company` empty after trimming.
- `422`: `role` empty after trimming.
- `422`: invalid `status`.
- `422`: unknown field in request body.

**GET /applications/{id}**
- `200`: returns the application.
- `404`: nonexistent id, body is `{ "detail": "Application not found" }`.

**PUT /applications/{id}**
- `200`: updates fields, sets `updated_at` to current time.
- `200`: omitted optional fields are set to `null`.
- `200`: accepts empty optional strings and stores them as empty strings.
- `200`: keeps the same non-empty `url` on the same application.
- `404`: nonexistent id, body is `{ "detail": "Application not found" }`.
- `409`: duplicate non-empty `url` from another application, body is `{ "detail": "Application URL already exists" }`.
- `422`: `company` empty after trimming.
- `422`: `role` empty after trimming.
- `422`: invalid `status`.
- `422`: unknown field in request body.

**DELETE /applications/{id}**
- `204`: deletes the application.
- `404`: nonexistent id, body is `{ "detail": "Application not found" }`.

**GET /cv-sources**
- `200`: returns editable CV source slugs.

**POST /cv-sources**
- `201`: creates a Markdown CV source file.
- `409`: slug already exists.
- `422`: invalid slug.
- `422`: empty `markdown_content` or request body contains unknown fields.

**GET /cv-sources/{slug}**
- `200`: returns Markdown content.
- `404`: nonexistent CV source.
- `422`: invalid slug.

**PUT /cv-sources/{slug}**
- `200`: replaces Markdown content.
- `404`: nonexistent CV source.
- `422`: invalid slug.
- `422`: empty `markdown_content` or request body contains unknown fields.

**DELETE /cv-sources/{slug}**
- `204`: deletes the Markdown source file.
- `404`: nonexistent CV source.
- `422`: invalid slug.

**GET /cv-sources/{slug}/download.pdf**
- `200`: generates and returns a PDF without storing generated HTML/PDF.
- `404`: nonexistent CV source.
- `422`: invalid slug.
