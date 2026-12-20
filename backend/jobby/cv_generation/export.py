from __future__ import annotations

from pathlib import Path

from weasyprint import HTML


def export_pdf(input_path: Path, output_path: Path) -> int:
    rendered_document = HTML(
        filename=str(input_path),
        base_url=str(input_path.parent),
    ).render()
    rendered_document.write_pdf(str(output_path))
    return len(rendered_document.pages)
