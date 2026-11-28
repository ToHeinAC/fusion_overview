"""Validation of the fusion map's data layer (web/fusion-map.html): pure, no I/O.

The rules' values (allowed enums, required fields, map bounds) come from the page's
``fusion-schema`` block, so the page and these checks share one definition.
"""

import re
from collections.abc import Mapping, Sequence
from datetime import date
from typing import Any, cast

_DATE = re.compile(r"\d{4}-\d{2}-\d{2}")
_ENUM_FIELDS = ("kind", "approach", "status", "region")
_URL_FIELDS = ("website", "news_url")


def _is_date(value: object) -> bool:
    if not isinstance(value, str) or not _DATE.fullmatch(value):
        return False
    try:
        date.fromisoformat(value)
    except ValueError:
        return False
    return True


def _is_https(value: object) -> bool:
    return isinstance(value, str) and value.startswith("https://") and len(value) > 8


def _in_range(value: object, bounds: Sequence[float]) -> bool:
    if isinstance(value, bool) or not isinstance(value, int | float):
        return False
    return bounds[0] <= value <= bounds[1]


def _entry_errors(entry: Mapping[str, Any], schema: Mapping[str, Any]) -> list[str]:
    errors: list[str] = []
    kind = entry.get("kind")
    required = [*schema["required"]["all"], *schema["required"].get(kind, [])]
    on_map = entry.get("region") == "europe" and kind in schema["map_kinds"]
    if on_map:
        required += ["lat", "lon"]
    errors += [f"missing field '{field}'" for field in required if field not in entry]

    for field in _ENUM_FIELDS:
        if field in entry and entry[field] not in schema[field]:
            errors.append(f"{field} '{entry[field]}' unknown")

    urls = [(field, entry[field]) for field in _URL_FIELDS if field in entry]
    urls += [("sources", url) for url in entry.get("sources", [])]
    errors += [f"{field} '{url}' is not an https URL" for field, url in urls if not _is_https(url)]

    if "checked" in entry and not _is_date(entry["checked"]):
        errors.append(f"checked '{entry['checked']}' is not a date (YYYY-MM-DD)")

    if on_map and "lat" in entry and "lon" in entry:
        lat, lon = entry["lat"], entry["lon"]
        bounds = schema["europe_bounds"]
        if not (_in_range(lat, bounds["lat"]) and _in_range(lon, bounds["lon"])):
            errors.append(f"position lat {lat!r}, lon {lon!r} is outside the Europe map area")
    return errors


def validate(data: Any, schema: Mapping[str, Any]) -> list[str]:
    """Return one message per rule violation in ``data``; an empty list means valid.

    Messages name the entry by id, e.g. ``Entry 'wendelstein-7x': status 'running' unknown``.
    """
    top = cast("dict[str, Any]", data) if isinstance(data, dict) else {}
    if not isinstance(top.get("entries"), list):
        return ["Data must be an object with 'updated' and 'entries'"]
    errors: list[str] = []
    if not _is_date(top.get("updated")):
        errors.append(f"updated '{top.get('updated')}' is not a date (YYYY-MM-DD)")

    seen: set[object] = set()
    for number, entry in enumerate(top["entries"], start=1):
        if not isinstance(entry, dict):
            errors.append(f"Entry #{number}: not an object")
            continue
        fields = cast("dict[str, Any]", entry)
        label = f"Entry '{fields['id']}'" if "id" in fields else f"Entry #{number}"
        if fields.get("id") in seen:
            errors.append(f"{label}: duplicate id")
        seen.add(fields.get("id"))
        errors += [f"{label}: {message}" for message in _entry_errors(fields, schema)]
    return errors
