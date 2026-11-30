"""Validation of the fusion map's data layer (web/fusion-map.html): pure, no I/O.

The rules' values (allowed enums, required fields, valid coordinates) come from the page's
``fusion-schema`` block, so the page and these checks share one definition.
"""

import re
from collections.abc import Hashable, Mapping, Sequence
from datetime import date
from typing import Any, cast

_DATE = re.compile(r"\d{4}-\d{2}-\d{2}")
_MONTH = re.compile(r"\d{4}-(0[1-9]|1[0-2])")
_CURRENCY = re.compile(r"[A-Z]{3}")
_ENUM_FIELDS = ("kind", "approach", "status", "region")
_URL_FIELDS = ("website", "news_url")
_LIST_FIELDS = ("sources", "research_topics", "milestones")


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
    on_map = kind in schema["map_kinds"]
    if on_map:
        required += ["lat", "lon"]
    errors += [f"missing field '{field}'" for field in required if field not in entry]

    for field in _ENUM_FIELDS:
        if field in entry and entry[field] not in schema[field]:
            errors.append(f"{field} '{entry[field]}' unknown")

    urls = [(field, entry[field]) for field in _URL_FIELDS if field in entry]
    sources = entry.get("sources", [])
    if isinstance(sources, list):
        urls += [("sources", url) for url in cast("list[object]", sources)]
    errors += [f"{field} '{url}' is not an https URL" for field, url in urls if not _is_https(url)]

    if "checked" in entry and not _is_date(entry["checked"]):
        errors.append(f"checked '{entry['checked']}' is not a date (YYYY-MM-DD)")

    if on_map and "lat" in entry and "lon" in entry:
        lat, lon = entry["lat"], entry["lon"]
        bounds = schema["map_bounds"]
        if not (_in_range(lat, bounds["lat"]) and _in_range(lon, bounds["lon"])):
            errors.append(f"position lat {lat!r}, lon {lon!r} is outside the map area")
    return errors


def _type_errors(entry: Mapping[str, Any]) -> list[str]:
    """Types of the fields the page draws, so a file that passes can't break the map."""
    errors = ["name must be text"] if not isinstance(entry.get("name", ""), str) else []
    errors += [
        f"{f} must be a list" for f in _LIST_FIELDS if not isinstance(entry.get(f, []), list)
    ]
    milestones = entry.get("milestones")
    if isinstance(milestones, list):
        items = cast("list[object]", milestones)
        if not all(isinstance(m, dict) for m in items):
            errors.append("milestones must be a list of {year, goal} objects")
    return errors


def _is_positive(value: object) -> bool:
    return not isinstance(value, bool) and isinstance(value, int | float) and value > 0


def _funding_errors(entry: Mapping[str, Any], schema: Mapping[str, Any]) -> list[str]:
    """``funding`` as the Companies table shows and ranks it: reported amount plus ``usd_m``."""
    if "funding" not in entry:
        return []
    funding = entry["funding"]
    if not isinstance(funding, dict):
        return ["funding must be an object"]
    fields = cast("dict[str, Any]", funding)
    required = ("amount", "currency", "unit", "as_of", "usd_m")
    errors = [f"funding missing '{f}'" for f in required if f not in fields]
    for f in ("amount", "usd_m"):
        if f in fields and not _is_positive(fields[f]):
            errors.append(f"funding {f} must be a positive number")
    if "unit" in fields and fields["unit"] not in schema["funding_unit"]:
        errors.append(f"funding unit '{fields['unit']}' unknown")
    currency = fields.get("currency", "EUR")
    if not (isinstance(currency, str) and _CURRENCY.fullmatch(currency)):
        errors.append(f"funding currency '{currency}' is not a currency code (e.g. EUR)")
    as_of = fields.get("as_of", "2000-01")
    if not (isinstance(as_of, str) and _MONTH.fullmatch(as_of)):
        errors.append(f"funding as_of '{as_of}' is not a month (YYYY-MM)")
    return errors


def _is_company(value: object, company_ids: set[object]) -> bool:
    """A set lookup raises on lists and objects; those are never a company id."""
    return isinstance(value, Hashable) and value in company_ids


def _portfolio_errors(entry: Mapping[str, Any], company_ids: set[object]) -> list[str]:
    portfolio = entry.get("invests_in", [])
    if not isinstance(portfolio, list):
        return ["invests_in must be a list of company ids"]
    ids = cast("list[object]", portfolio)
    return [f"invests_in '{i}' is not a company id" for i in ids if not _is_company(i, company_ids)]


def _topic_errors(entry: Mapping[str, Any], schema: Mapping[str, Any]) -> list[str]:
    """An institute shows in the Research section of each topic, so it needs at least one."""
    if "topics" not in entry:
        return []
    topics = entry["topics"]
    if not isinstance(topics, list):
        return ["topics must be a list"]
    if not topics:
        return ["topics must list at least one topic"]
    known = schema["topics"]
    return [f"topics '{t}' unknown" for t in cast("list[object]", topics) if t not in known]


def _collaboration_errors(entry: Mapping[str, Any], company_ids: set[object]) -> list[str]:
    """A collaboration is verified by its https source and points to an existing company."""
    collabs = cast("object", entry.get("collaborations", []))
    items = cast("list[object]", collabs) if isinstance(collabs, list) else None
    if items is None or not all(isinstance(c, dict) for c in items):
        return ["collaborations must be a list of {company, source, note} objects"]
    errors: list[str] = []
    for collab in cast("list[dict[str, Any]]", items):
        errors += [f"collaboration missing '{f}'" for f in ("company", "source") if f not in collab]
        if "company" in collab and not _is_company(collab["company"], company_ids):
            errors.append(f"collaboration company '{collab['company']}' is not a company id")
        if "source" in collab and not _is_https(collab["source"]):
            errors.append(f"collaboration source '{collab['source']}' is not an https URL")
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
    entries = [cast("dict[str, Any]", e) for e in top["entries"] if isinstance(e, dict)]
    company_ids: set[object] = {e.get("id") for e in entries if e.get("kind") == "company"}
    for number, entry in enumerate(top["entries"], start=1):
        if not isinstance(entry, dict):
            errors.append(f"Entry #{number}: not an object")
            continue
        fields = cast("dict[str, Any]", entry)
        label = f"Entry '{fields['id']}'" if "id" in fields else f"Entry #{number}"
        if fields.get("id") in seen:
            errors.append(f"{label}: duplicate id")
        seen.add(fields.get("id"))
        messages = _entry_errors(fields, schema) + _type_errors(fields)
        messages += _funding_errors(fields, schema) + _portfolio_errors(fields, company_ids)
        messages += _topic_errors(fields, schema) + _collaboration_errors(fields, company_ids)
        errors += [f"{label}: {message}" for message in messages]
    return errors
