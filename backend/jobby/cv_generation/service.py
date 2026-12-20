from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
import re
import shutil
import tempfile

from jobby.cv_generation.config import load_config
from jobby.cv_generation.export import export_pdf
from jobby.cv_generation.parser import parse_markdown_cv
from jobby.cv_generation.render import render_html_document


PACKAGE_ROOT = Path(__file__).resolve().parent
DEFAULT_STORAGE_ROOT = PACKAGE_ROOT
DEFAULT_PROFILE_FILENAME = "dimitrios_international.json"
SLUG_RE = re.compile(r"^[a-z0-9][a-z0-9_-]*$")


class CvSourceAlreadyExistsError(Exception):
    pass


class InvalidCvSourceSlugError(Exception):
    pass


class MissingCvSourceError(Exception):
    pass


@dataclass(frozen=True)
class CvSource:
    slug: str
    markdown_content: str


@dataclass(frozen=True)
class CvSourceSummary:
    slug: str
    role: str
    filename: str
    updated_at: datetime


@dataclass(frozen=True)
class GeneratedCvDownload:
    filename: str
    pdf_content: bytes
    page_count: int


class CvSourceLibrary:
    def __init__(
        self,
        *,
        storage_root: Path = DEFAULT_STORAGE_ROOT,
        profile_filename: str = DEFAULT_PROFILE_FILENAME,
    ) -> None:
        self.storage_root = storage_root
        self.content_dir = storage_root / "content"
        self.profile_path = storage_root / "profiles" / profile_filename
        self.template_root = storage_root / "templates"

    def list_cv_sources(self) -> list[CvSourceSummary]:
        self.content_dir.mkdir(parents=True, exist_ok=True)
        cv_source_summaries = [
            self._markdown_path_to_summary(markdown_path)
            for markdown_path in self.content_dir.glob("*.md")
            if self._is_valid_slug(markdown_path.stem)
        ]
        return sorted(
            cv_source_summaries,
            key=lambda cv_source_summary: cv_source_summary.updated_at,
            reverse=True,
        )

    def get_cv_source(self, slug: str) -> CvSource:
        markdown_path = self._get_markdown_path(slug)
        if not markdown_path.exists():
            raise MissingCvSourceError(slug)

        return CvSource(slug=slug, markdown_content=markdown_path.read_text())

    def create_cv_source(self, *, slug: str, markdown_content: str) -> CvSource:
        markdown_path = self._get_markdown_path(slug)
        if markdown_path.exists():
            raise CvSourceAlreadyExistsError(slug)

        self.content_dir.mkdir(parents=True, exist_ok=True)
        markdown_path.write_text(markdown_content)
        return CvSource(slug=slug, markdown_content=markdown_content)

    def update_cv_source(self, *, slug: str, markdown_content: str) -> CvSource:
        markdown_path = self._get_markdown_path(slug)
        if not markdown_path.exists():
            raise MissingCvSourceError(slug)

        markdown_path.write_text(markdown_content)
        return CvSource(slug=slug, markdown_content=markdown_content)

    def delete_cv_source(self, slug: str) -> None:
        markdown_path = self._get_markdown_path(slug)
        if not markdown_path.exists():
            raise MissingCvSourceError(slug)

        markdown_path.unlink()

    def generate_pdf_download(self, slug: str) -> GeneratedCvDownload:
        cv_source = self.get_cv_source(slug)
        profile = load_config(self.profile_path)
        parsed_cv = parse_markdown_cv(cv_source.markdown_content)
        role = parsed_cv["metadata"].get("role")
        if not role:
            raise ValueError(f"Missing required 'role' frontmatter in {slug}.md")

        cv_data = {**profile, "role": role, "sections": parsed_cv["sections"], "compact": False}
        cv_data["contact"]["order"] = cv_data["contact_order"]

        with tempfile.TemporaryDirectory(prefix="jobby-cv-") as temporary_directory:
            temporary_root = Path(temporary_directory)
            css_filename = self._copy_template_css(cv_data["template"], temporary_root)
            image_path = cv_data.get("image")
            if image_path:
                cv_data["image"] = self._copy_image_asset_if_present(image_path, temporary_root)

            html_path = temporary_root / f"{slug}.html"
            pdf_path = temporary_root / f"{slug}.pdf"

            self._write_html(cv_data=cv_data, css_filename=css_filename, html_path=html_path)
            page_count = export_pdf(html_path, pdf_path)
            if page_count > 1 and not cv_data["compact"]:
                cv_data["compact"] = True
                self._write_html(cv_data=cv_data, css_filename=css_filename, html_path=html_path)
                page_count = export_pdf(html_path, pdf_path)

            return GeneratedCvDownload(
                filename=f"{slug.replace('_', '-')}.pdf",
                pdf_content=pdf_path.read_bytes(),
                page_count=page_count,
            )

    def _get_markdown_path(self, slug: str) -> Path:
        if not self._is_valid_slug(slug):
            raise InvalidCvSourceSlugError(slug)

        return self.content_dir / f"{slug}.md"

    def _markdown_path_to_summary(self, markdown_path: Path) -> CvSourceSummary:
        parsed_cv = parse_markdown_cv(markdown_path.read_text())
        role = parsed_cv["metadata"].get("role", markdown_path.stem.replace("_", " ").title())
        return CvSourceSummary(
            slug=markdown_path.stem,
            role=role,
            filename=f"{markdown_path.stem.replace('_', '-')}.pdf",
            updated_at=datetime.fromtimestamp(markdown_path.stat().st_mtime, tz=UTC),
        )

    def _is_valid_slug(self, slug: str) -> bool:
        return SLUG_RE.fullmatch(slug) is not None

    def _copy_template_css(self, template_name: str, temporary_root: Path) -> str:
        source = self.template_root / template_name / "template.css"
        if not source.exists():
            raise FileNotFoundError(f"Template CSS not found: {source}")

        target = temporary_root / f"{template_name}.css"
        shutil.copy2(source, target)
        return target.name

    def _copy_image_asset_if_present(self, image_path: str, temporary_root: Path) -> str:
        source = (self.profile_path.parent / image_path).resolve()
        if not source.exists():
            return ""

        assets_dir = temporary_root / "assets"
        assets_dir.mkdir(parents=True, exist_ok=True)
        target = assets_dir / source.name
        shutil.copy2(source, target)
        return str(Path("assets") / target.name)

    def _write_html(self, *, cv_data: dict, css_filename: str, html_path: Path) -> None:
        html = render_html_document(cv_data, css_filename)
        html_path.write_text(html)
