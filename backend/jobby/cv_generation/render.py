from __future__ import annotations

from html import escape
import re
from urllib.parse import urlparse


STRONG_RE = re.compile(r"\*\*([^*]+)\*\*")
EM_RE = re.compile(r"\*([^*]+)\*")


def render_inline_markdown(text: str) -> str:
    rendered = escape(text)
    rendered = STRONG_RE.sub(lambda match: f"<strong>{escape(match.group(1))}</strong>", rendered)
    rendered = EM_RE.sub(lambda match: f"<em>{escape(match.group(1))}</em>", rendered)
    return rendered


def format_contact_text(kind: str, value: str) -> str:
    if kind == "email":
        return value
    parsed = urlparse(value)
    host = parsed.netloc or parsed.path
    path = parsed.path.rstrip("/")
    text = f"{host}{path}".rstrip("/")
    return text.replace("www.", "")


def icon_svg(kind: str) -> str:
    icons = {
        "email": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 6.75A1.75 1.75 0 0 1 4.75 5h14.5A1.75 1.75 0 0 1 21 6.75v10.5A1.75 1.75 0 0 1 19.25 19H4.75A1.75 1.75 0 0 1 3 17.25V6.75Zm1.7-.25L12 11.63 19.3 6.5H4.7Zm14.8 1.83-6.92 4.86a1 1 0 0 1-1.16 0L4.5 8.33v8.92c0 .14.11.25.25.25h14.5c.14 0 .25-.11.25-.25V8.33Z"/></svg>',
        "website": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18Zm6.92 8h-3.03a14.2 14.2 0 0 0-1.32-5.03A7.52 7.52 0 0 1 18.92 11Zm-6.17-5.42c.73 1.05 1.59 3.03 1.88 5.42h-5.26c.29-2.39 1.15-4.37 1.88-5.42.24-.03.5-.08.75-.08s.51.05.75.08ZM9.43 5.97A14.2 14.2 0 0 0 8.11 11H5.08a7.52 7.52 0 0 1 4.35-5.03ZM5.08 13h3.03c.12 1.77.57 3.49 1.32 5.03A7.52 7.52 0 0 1 5.08 13Zm6.17 5.42c-.73-1.05-1.59-3.03-1.88-5.42h5.26c-.29 2.39-1.15 4.37-1.88 5.42-.24.03-.5.08-.75.08s-.51-.05-.75-.08Zm3.32-.39A14.2 14.2 0 0 0 15.89 13h3.03a7.52 7.52 0 0 1-4.35 5.03Z"/></svg>',
        "github": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2.75a9.25 9.25 0 0 0-2.92 18.03c.46.08.63-.2.63-.45l-.01-1.58c-2.58.56-3.12-1.1-3.12-1.1-.42-1.07-1.03-1.35-1.03-1.35-.84-.58.06-.57.06-.57.93.07 1.42.96 1.42.96.83 1.42 2.17 1.01 2.7.77.08-.6.32-1.01.58-1.24-2.06-.24-4.23-1.03-4.23-4.59 0-1.01.36-1.84.95-2.49-.09-.23-.41-1.17.09-2.44 0 0 .78-.25 2.55.95a8.83 8.83 0 0 1 4.64 0c1.77-1.2 2.55-.95 2.55-.95.5 1.27.18 2.21.09 2.44.59.65.95 1.48.95 2.49 0 3.57-2.18 4.35-4.25 4.58.33.29.63.86.63 1.73l-.01 2.56c0 .25.17.54.64.45A9.25 9.25 0 0 0 12 2.75Z"/></svg>',
        "linkedin": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6.53 8.53A1.53 1.53 0 1 1 6.52 5.47a1.53 1.53 0 0 1 .01 3.06ZM5.25 9.75h2.56V18H5.25V9.75Zm4.16 0h2.45v1.13h.03c.34-.65 1.17-1.34 2.41-1.34 2.58 0 3.06 1.7 3.06 3.91V18H14.8v-3.98c0-.95-.02-2.17-1.32-2.17-1.32 0-1.52 1.03-1.52 2.1V18H9.41V9.75Z"/></svg>',
    }
    return icons[kind]


def render_contact(contact: dict) -> str:
    items = []
    contact_order = contact.get("order", ["email", "website", "github", "linkedin"])

    for key in contact_order:
        value = contact.get(key)
        if not value:
            continue
        href = f"mailto:{value}" if key == "email" else value
        text = format_contact_text(key, value)
        items.append(
            '<div class="contact-item">'
            f'<span class="contact-icon">{icon_svg(key)}</span>'
            f'<a class="contact-text" href="{escape(href)}" target="_blank" rel="noreferrer">'
            f"{escape(text)}</a>"
            "</div>"
        )

    rows = []
    if items:
        rows.append(f'<div class="contact-links">{"".join(items)}</div>')

    for key in ["languages", "location"]:
        value = contact.get(key)
        if value:
            rows.append(f'<div class="contact-meta">{escape(value)}</div>')

    return "\n".join(rows)


def render_sections(sections: list[dict]) -> str:
    section_html = []
    for section in sections:
        if section["bullets_only"]:
            if section["name"] == "Skills":
                bullet_items = []
                for bullet_item in section["bullets_only"]:
                    if isinstance(bullet_item, dict) and bullet_item.get("label"):
                        bullet_items.append(
                            f'<li><span class="skill-label">{escape(bullet_item["label"])}</span> '
                            f'<span class="skill-value">{render_inline_markdown(bullet_item["value"])}</span></li>',
                        )
                    else:
                        bullet_text = bullet_item if isinstance(bullet_item, str) else bullet_item["value"]
                        bullet_items.append(
                            f'<li><span class="skill-value">{render_inline_markdown(bullet_text)}</span></li>',
                        )
                bullets_html = "".join(bullet_items)
            else:
                bullets_html = "".join(f"<li>{render_inline_markdown(item)}</li>" for item in section["bullets_only"])
            section_html.append(
                "\n".join(
                    [
                        '<section class="cv-section">',
                        f'  <h2 class="section-title">{render_inline_markdown(section["name"])}</h2>',
                        '  <div class="section-body">',
                        f'    <ul class="entry-list skill-list">{bullets_html}</ul>',
                        "  </div>",
                        "</section>",
                    ]
                )
            )
            continue

        entries_html = []
        for entry in section["entries"]:
            bullets_html = "".join(
                (
                    f'<li><span class="skill-label">{escape(item["label"])}</span> '
                    f'<span class="skill-value">{render_inline_markdown(item["value"])}</span></li>'
                )
                if isinstance(item, dict) and item.get("label")
                else f"<li>{render_inline_markdown(item if isinstance(item, str) else item['value'])}</li>"
                for item in entry["bullets"]
            )
            subtitle_html = (
                f'<div class="entry-subtitle">{render_inline_markdown(entry["subtitle"])}</div>'
                if entry["subtitle"]
                else ""
            )
            entries_html.append(
                "\n".join(
                    [
                        '<article class="entry">',
                        f'  <h3 class="entry-title">{render_inline_markdown(entry["title"])}</h3>',
                        f"  {subtitle_html}" if subtitle_html else "",
                        f'  <ul class="entry-list">{bullets_html}</ul>' if bullets_html else "",
                        "</article>",
                    ]
                )
            )

        section_html.append(
            "\n".join(
                [
                    '<section class="cv-section">',
                    f'  <h2 class="section-title">{render_inline_markdown(section["name"])}</h2>',
                    '  <div class="section-body">',
                    *[f"    {line}" for block in entries_html for line in block.splitlines()],
                    "  </div>",
                    "</section>",
                ]
            )
        )
    return "\n".join(section_html)


def render_html_document(cv: dict, css_filename: str) -> str:
    accent_color = cv["theme"]["accent_color"]
    body_class = "compact" if cv.get("compact") else ""
    image_html = ""
    if cv.get("image"):
        image_html = (
            f'<div class="hero-photo-wrap"><img class="hero-photo" src="{escape(cv["image"])}" '
            f'alt="Headshot"></div>'
        )

    sections_html = render_sections(cv["sections"])
    contact_html = render_contact(cv["contact"])

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{escape(cv["name"])} - {escape(cv["role"])}</title>
  <style>:root {{ --accent: {escape(accent_color)}; }}</style>
  <link rel="stylesheet" href="{escape(css_filename)}">
</head>
<body class="{body_class}">
  <main class="page">
    <header class="hero">
      <div class="hero-main">
        {image_html}
        <div class="hero-copy">
          <h1 class="name">{escape(cv["name"])}</h1>
          <p class="role">{escape(cv["role"])}</p>
          <div class="contact">
            {contact_html}
          </div>
        </div>
      </div>
    </header>
    {sections_html}
  </main>
</body>
</html>
"""
