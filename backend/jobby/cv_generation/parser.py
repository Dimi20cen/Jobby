from __future__ import annotations

import re


STRONG_PREFIX_RE = re.compile(r"^\*\*([^*]+):\*\*\s*(.+)$")


def parse_labelled_bullet(content: str) -> dict | str:
    strong_match = STRONG_PREFIX_RE.match(content)
    if not strong_match:
        return content
    label, value = strong_match.groups()
    return {"label": f"{label}:", "value": value}


def parse_frontmatter(lines: list[str]) -> tuple[dict, int]:
    metadata = {}
    if not lines or lines[0].strip() != "---":
        return metadata, 0

    index = 1
    while index < len(lines):
        line = lines[index].strip()
        if line == "---":
            return metadata, index + 1
        if ":" not in line:
            raise ValueError(f"Invalid frontmatter line: {lines[index]}")
        key, value = line.split(":", 1)
        metadata[key.strip()] = value.strip()
        index += 1

    raise ValueError("Unterminated frontmatter block.")


def parse_markdown_cv(markdown_text: str) -> dict:
    lines = [line.rstrip() for line in markdown_text.splitlines()]
    metadata, i = parse_frontmatter(lines)

    def skip_blanks(index: int) -> int:
        while index < len(lines) and not lines[index].strip():
            index += 1
        return index

    sections = []
    while i < len(lines):
        i = skip_blanks(i)
        if i >= len(lines):
            break
        if not lines[i].startswith("## "):
            raise ValueError(f"Expected section heading, got: {lines[i]}")

        section_name = lines[i][3:].strip()
        i += 1
        i = skip_blanks(i)
        entries = []
        bullets_only = []

        while i < len(lines) and lines[i].startswith("- "):
            bullet_content = lines[i][2:].strip()
            bullet_text = parse_labelled_bullet(bullet_content) if section_name == "Skills" else bullet_content
            bullets_only.append(bullet_text)
            i += 1

        if bullets_only:
            sections.append({"name": section_name, "entries": [], "bullets_only": bullets_only})
            continue

        while i < len(lines) and not lines[i].startswith("## "):
            if not lines[i].startswith("### "):
                raise ValueError(f"Expected entry heading inside section '{section_name}', got: {lines[i]}")

            title = lines[i][4:].strip()
            i += 1
            i = skip_blanks(i)

            subtitle = ""
            if i < len(lines) and lines[i].startswith("*") and lines[i].endswith("*"):
                subtitle = lines[i].strip("*").strip()
                i += 1

            i = skip_blanks(i)
            bullets = []
            while i < len(lines) and lines[i].startswith("- "):
                bullets.append(parse_labelled_bullet(lines[i][2:].strip()))
                i += 1

            entries.append({"title": title, "subtitle": subtitle, "bullets": bullets})
            i = skip_blanks(i)

        sections.append({"name": section_name, "entries": entries, "bullets_only": []})

    return {"metadata": metadata, "sections": sections}
