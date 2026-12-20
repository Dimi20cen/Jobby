from __future__ import annotations

import json
from pathlib import Path
from typing import Any


def _require(config: dict, key: str):
    if key not in config or config[key] in (None, ""):
        raise ValueError(f"Missing required config field: {key}")
    return config[key]


def _load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text())


def _deep_merge(base: dict[str, Any], override: dict[str, Any]) -> dict[str, Any]:
    merged: dict[str, Any] = dict(base)
    for key, value in override.items():
        if isinstance(value, dict) and isinstance(base.get(key), dict):
            merged[key] = _deep_merge(base[key], value)
        else:
            merged[key] = value
    return merged


def load_config(path: Path) -> dict:
    data = _load_json(path)

    profile_path = data.get("profile")
    if profile_path:
        profile_data = _load_json((path.parent / profile_path).resolve())
        data = _deep_merge(profile_data, data)
        data.pop("profile", None)

    name = _require(data, "name")
    template = data.get("template", "classic")
    contact = data.get("contact", {})
    theme = data.get("theme", {})
    contact_order = data.get("contact_order", ["email", "website", "github", "linkedin"])

    if not isinstance(contact, dict):
        raise ValueError("Config field 'contact' must be an object.")
    if not isinstance(theme, dict):
        raise ValueError("Config field 'theme' must be an object.")
    if not isinstance(contact_order, list) or not all(isinstance(item, str) for item in contact_order):
        raise ValueError("Config field 'contact_order' must be an array of strings.")

    allowed_contact_keys = {"email", "website", "github", "linkedin"}
    invalid_keys = [item for item in contact_order if item not in allowed_contact_keys]
    if invalid_keys:
        raise ValueError(
            "Config field 'contact_order' contains unsupported keys: "
            + ", ".join(invalid_keys)
        )

    return {
        "name": name,
        "role": data.get("role", ""),
        "image": data.get("image", ""),
        "template": template,
        "contact_order": contact_order,
        "theme": {
            "accent_color": theme.get("accent_color", "#63649e"),
        },
        "contact": {
            "email": contact.get("email", ""),
            "website": contact.get("website", ""),
            "github": contact.get("github", ""),
            "linkedin": contact.get("linkedin", ""),
            "languages": contact.get("languages", ""),
            "location": contact.get("location", ""),
        },
    }
