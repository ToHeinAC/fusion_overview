"""The data layer of web/fusion-map.html: shipped blocks parse and validate, each rule fires."""

import copy
import json
import re
import shutil
import subprocess
from collections import Counter
from pathlib import Path
from typing import Any

import pytest

from app.fusion_data import validate

HTML = Path(__file__).resolve().parents[1] / "web" / "fusion-map.html"


def read_block(block_id: str) -> Any:
    html = HTML.read_text(encoding="utf-8")
    pattern = rf'<script type="application/json" id="{block_id}">(.*?)</script>'
    match = re.search(pattern, html, re.DOTALL)
    assert match, f"no {block_id} block in {HTML.name}"
    return json.loads(match.group(1))


@pytest.fixture(scope="module")
def schema() -> Any:
    return read_block("fusion-schema")


@pytest.fixture(scope="module")
def shipped() -> Any:
    return read_block("fusion-data")


DEVICE: dict[str, Any] = {
    "id": "test-tokamak",
    "name": "Test Tokamak",
    "kind": "device",
    "region": "europe",
    "country": "DE",
    "city": "Garching",
    "description": "A synthetic machine.",
    "website": "https://example.org",
    "checked": "2026-11-28",
    "approach": "tokamak",
    "status": "operating",
    "lat": 48.26,
    "lon": 11.67,
}


def data_with(**changes: Any) -> dict[str, Any]:
    """One valid device with ``changes`` applied; a value of None removes the field."""
    entry = copy.deepcopy(DEVICE)
    for key, value in changes.items():
        if value is None:
            entry.pop(key, None)
        else:
            entry[key] = value
    return {"updated": "2026-11-28", "entries": [entry]}


def test_shipped_data_is_valid(shipped: Any, schema: Any) -> None:
    assert validate(shipped, schema) == []


def test_shipped_seed_size_and_fields(shipped: Any) -> None:
    entries = shipped["entries"]
    europe = [e for e in entries if e["region"] == "europe" and e["kind"] in {"device", "company"}]
    assert 20 <= len(europe) <= 30
    assert all(e.get("website") and e.get("checked") for e in entries)


def test_shipped_non_europe_seed(shipped: Any) -> None:
    outside = [
        e
        for e in shipped["entries"]
        if e["region"] != "europe" and e["kind"] in {"device", "company"}
    ]
    assert 25 <= len(outside) <= 40
    per_region = Counter(e["region"] for e in outside)
    assert set(per_region) == {"americas", "asia-middle-east"}
    assert min(per_region.values()) >= 10
    assert all("lat" in e and "lon" in e for e in outside)


def test_synthetic_entry_is_valid(schema: Any) -> None:
    assert validate(data_with(), schema) == []


@pytest.mark.parametrize(
    ("changes", "error"),
    [
        ({"website": None}, "Entry 'test-tokamak': missing field 'website'"),
        ({"status": None}, "Entry 'test-tokamak': missing field 'status'"),
        ({"lat": None}, "Entry 'test-tokamak': missing field 'lat'"),
        ({"kind": "reactor"}, "Entry 'test-tokamak': kind 'reactor' unknown"),
        ({"approach": "pinch"}, "Entry 'test-tokamak': approach 'pinch' unknown"),
        ({"status": "running"}, "Entry 'test-tokamak': status 'running' unknown"),
        ({"region": "mars"}, "Entry 'test-tokamak': region 'mars' unknown"),
        (
            {"website": "http://example.org"},
            "Entry 'test-tokamak': website 'http://example.org' is not an https URL",
        ),
        (
            {"news_url": "ftp://example.org"},
            "Entry 'test-tokamak': news_url 'ftp://example.org' is not an https URL",
        ),
        (
            {"sources": ["https://example.org", "example.org"]},
            "Entry 'test-tokamak': sources 'example.org' is not an https URL",
        ),
        (
            {"checked": "2026-13-01"},
            "Entry 'test-tokamak': checked '2026-13-01' is not a date (YYYY-MM-DD)",
        ),
        (
            {"checked": "28.11.2026"},
            "Entry 'test-tokamak': checked '28.11.2026' is not a date (YYYY-MM-DD)",
        ),
        (
            {"lon": -180.5},
            "Entry 'test-tokamak': position lat 48.26, lon -180.5 is outside the map area",
        ),
        (
            {"lat": 91},
            "Entry 'test-tokamak': position lat 91, lon 11.67 is outside the map area",
        ),
        (
            {"lat": "48"},
            "Entry 'test-tokamak': position lat '48', lon 11.67 is outside the map area",
        ),
        ({"name": 5}, "Entry 'test-tokamak': name must be text"),
        ({"sources": "https://example.org"}, "Entry 'test-tokamak': sources must be a list"),
        ({"research_topics": "magnets"}, "Entry 'test-tokamak': research_topics must be a list"),
        ({"milestones": {"2030": "DEMO"}}, "Entry 'test-tokamak': milestones must be a list"),
        (
            {"milestones": [None]},
            "Entry 'test-tokamak': milestones must be a list of {year, goal} objects",
        ),
    ],
)
def test_validate_reports_rule_by_entry_id(
    schema: Any, changes: dict[str, Any], error: str
) -> None:
    assert validate(data_with(**changes), schema) == [error]


def test_duplicate_id(schema: Any) -> None:
    data = data_with()
    data["entries"].append(copy.deepcopy(DEVICE))
    assert validate(data, schema) == ["Entry 'test-tokamak': duplicate id"]


def test_kind_specific_required_field(schema: Any) -> None:
    data = data_with(kind="company", flagship=None)
    assert validate(data, schema) == ["Entry 'test-tokamak': missing field 'flagship'"]


@pytest.mark.parametrize("region", ["americas", "asia-middle-east"])
@pytest.mark.parametrize("kind", ["device", "company"])
def test_non_europe_entry_needs_position(schema: Any, region: str, kind: str) -> None:
    data = data_with(region=region, kind=kind, flagship="X-1", lat=None)
    assert validate(data, schema) == ["Entry 'test-tokamak': missing field 'lat'"]


def test_position_anywhere_on_the_map_is_valid(schema: Any) -> None:
    data = data_with(region="asia-middle-east", lat=-33.87, lon=151.21)  # Sydney
    assert validate(data, schema) == []


@pytest.mark.parametrize("lat", [-70.0, 85.0])
def test_position_off_the_visible_map_is_rejected(schema: Any, lat: float) -> None:
    """The map shows 84°N to 58°S; a valid entry must be visible as a dot."""
    assert validate(data_with(lat=lat), schema) == [
        f"Entry 'test-tokamak': position lat {lat}, lon 11.67 is outside the map area"
    ]


def test_investor_needs_position(schema: Any) -> None:
    data = data_with(kind="investor", invests_in=[], lat=None)
    assert validate(data, schema) == ["Entry 'test-tokamak': missing field 'lat'"]


def test_malformed_top_level(schema: Any) -> None:
    assert validate([], schema) == ["Data must be an object with 'updated' and 'entries'"]
    assert validate({"updated": "today", "entries": ["x"]}, schema) == [
        "updated 'today' is not a date (YYYY-MM-DD)",
        "Entry #1: not an object",
    ]


def investor_data(invests_in: Any) -> dict[str, Any]:
    """The synthetic device, a company `test-co` and an investor `test-vc` with ``invests_in``."""
    data = data_with()
    company = {**DEVICE, "id": "test-co", "kind": "company", "flagship": "X-1"}
    investor = {**DEVICE, "id": "test-vc", "kind": "investor", "invests_in": invests_in}
    for key in ("approach", "status"):
        investor.pop(key)
    data["entries"] += [company, investor]
    return data


def test_investor_in_existing_company_is_valid(schema: Any) -> None:
    assert validate(investor_data(["test-co"]), schema) == []


def test_investor_needs_invests_in(schema: Any) -> None:
    data = investor_data(["test-co"])
    del data["entries"][-1]["invests_in"]
    assert validate(data, schema) == ["Entry 'test-vc': missing field 'invests_in'"]


@pytest.mark.parametrize(
    ("invests_in", "error"),
    [
        (["test-co", "nope"], "Entry 'test-vc': invests_in 'nope' is not a company id"),
        (["test-tokamak"], "Entry 'test-vc': invests_in 'test-tokamak' is not a company id"),
        ("test-co", "Entry 'test-vc': invests_in must be a list of company ids"),
        ([["test-co"]], "Entry 'test-vc': invests_in '['test-co']' is not a company id"),
    ],
)
def test_invests_in_must_name_existing_companies(schema: Any, invests_in: Any, error: str) -> None:
    assert validate(investor_data(invests_in), schema) == [error]


def test_shipped_investors(shipped: Any) -> None:
    investors = [e for e in shipped["entries"] if e["kind"] == "investor"]
    assert len(investors) >= 5
    assert all(e["invests_in"] and e.get("sources") for e in investors)


FUNDING: dict[str, Any] = {
    "amount": 130,
    "currency": "EUR",
    "unit": "M",
    "as_of": "2025-06",
    "note": "Series A",
    "usd_m": 147,
}


def company_with(**funding_changes: Any) -> dict[str, Any]:
    """The synthetic entry as a company with ``FUNDING``; a value of None removes the field."""
    funding = {**FUNDING, **funding_changes}
    funding = {k: v for k, v in funding.items() if v is not None}
    return data_with(kind="company", flagship="X-1", funding=funding)


def test_company_with_funding_is_valid(schema: Any) -> None:
    assert validate(company_with(), schema) == []
    assert validate(company_with(note=None, unit="B", amount=1.3), schema) == []


@pytest.mark.parametrize("field", ["amount", "currency", "unit", "as_of", "usd_m"])
def test_funding_needs_each_field(schema: Any, field: str) -> None:
    assert validate(company_with(**{field: None}), schema) == [
        f"Entry 'test-tokamak': funding missing '{field}'"
    ]


@pytest.mark.parametrize(
    ("changes", "error"),
    [
        ({"usd_m": 0}, "funding usd_m must be a positive number"),
        ({"usd_m": "147"}, "funding usd_m must be a positive number"),
        ({"usd_m": True}, "funding usd_m must be a positive number"),
        ({"amount": -5}, "funding amount must be a positive number"),
        ({"unit": "K"}, "funding unit 'K' unknown"),
        ({"currency": "euro"}, "funding currency 'euro' is not a currency code (e.g. EUR)"),
        ({"as_of": "2025"}, "funding as_of '2025' is not a month (YYYY-MM)"),
        ({"as_of": "2025-13"}, "funding as_of '2025-13' is not a month (YYYY-MM)"),
    ],
)
def test_funding_rules(schema: Any, changes: dict[str, Any], error: str) -> None:
    assert validate(company_with(**changes), schema) == [f"Entry 'test-tokamak': {error}"]


def test_funding_must_be_an_object(schema: Any) -> None:
    data = data_with(kind="company", flagship="X-1", funding="EUR 130M")
    assert validate(data, schema) == ["Entry 'test-tokamak': funding must be an object"]


def test_shipped_funding_has_sources(shipped: Any) -> None:
    companies = [e for e in shipped["entries"] if e["kind"] == "company"]
    funded = [e for e in companies if "funding" in e]
    assert len(funded) >= len(companies) // 2
    assert all(e.get("sources") for e in funded)


IMPORT_ERRORS = Path(__file__).resolve().parent / "fixtures" / "import-errors.json"


def test_import_fixture_has_one_error_of_each_kind(schema: Any) -> None:
    """The file the page's Import is checked with by eye; its check must reject the same."""
    data = json.loads(IMPORT_ERRORS.read_text(encoding="utf-8"))
    assert validate(data, schema) == [
        "updated '30.11.2026' is not a date (YYYY-MM-DD)",
        "Entry #1: not an object",
        "Entry 'wendelstein-7x': status 'running' unknown",
        "Entry 'wendelstein-7x': duplicate id",
        "Entry 'no-website': missing field 'website'",
        "Entry 'bad-kind': kind 'reactor' unknown",
        "Entry 'bad-approach': approach 'pinch' unknown",
        "Entry 'bad-region': region 'mars' unknown",
        "Entry 'plain-http': website 'http://example.org' is not an https URL",
        "Entry 'bad-date': checked '2026-13-01' is not a date (YYYY-MM-DD)",
        "Entry 'off-map': position lat -70, lon 11.67 is outside the map area",
        "Entry 'vc-unknown': invests_in 'nope' is not a company id",
        "Entry 'vc-not-list': invests_in must be a list of company ids",
        "Entry 'name-number': name must be text",
        "Entry 'topics-text': research_topics must be a list",
        "Entry 'milestones-null': milestones must be a list of {year, goal} objects",
        "Entry 'funding-bad': funding missing 'as_of'",
        "Entry 'funding-bad': funding usd_m must be a positive number",
        "Entry 'funding-bad': funding currency 'euro' is not a currency code (e.g. EUR)",
        "Entry 'topic-unknown': topics 'magnets' unknown",
        "Entry 'topics-empty': topics must list at least one topic",
        "Entry 'topics-not-list': topics must be a list",
        "Entry 'collab-bad': collaboration company 'nope' is not a company id",
        "Entry 'collab-bad': collaboration source 'http://example.org' is not an https URL",
        "Entry 'collab-not-list': collaborations must be a list of {company, source, note} objects",
        "Entry 'collab-missing': collaboration missing 'company'",
        "Entry 'collab-missing': collaboration missing 'source'",
    ]


NODE = shutil.which("node")
PAGE_CHECK = re.compile(r"// --- Import check[^\n]*\n(.*?)// --- Export, import, reset", re.DOTALL)


def page_check(datasets: list[Any]) -> list[list[str]]:
    """Runs the page's import check (the JavaScript between its two markers) on each data set."""
    match = PAGE_CHECK.search(HTML.read_text(encoding="utf-8"))
    assert match, f"no import check in {HTML.name}"
    assert NODE
    script = (
        f"const schema = {json.dumps(read_block('fusion-schema'))};\n{match.group(1)}\n"
        "const sets = JSON.parse(require('fs').readFileSync(0, 'utf8'));\n"
        "process.stdout.write(JSON.stringify(sets.map(validate)));\n"
    )
    result = subprocess.run(
        [NODE, "-e", script],
        input=json.dumps(datasets),
        capture_output=True,
        text=True,
        check=True,
        timeout=30,
    )
    return json.loads(result.stdout)


@pytest.mark.skipif(NODE is None, reason="needs Node to run the page's JavaScript")
def test_page_check_agrees_with_validate(schema: Any, shipped: Any) -> None:
    """The page's import check is a copy of validate; both must give the same messages."""
    datasets = [shipped, json.loads(IMPORT_ERRORS.read_text(encoding="utf-8"))]
    assert page_check(datasets) == [validate(d, schema) for d in datasets]


def institute_data(**changes: Any) -> dict[str, Any]:
    """A company `test-co` and an institute `test-lab` with ``changes``; None removes a field."""
    company = {**DEVICE, "id": "test-co", "kind": "company", "flagship": "X-1"}
    institute = {
        **{k: v for k, v in DEVICE.items() if k not in {"approach", "status", "lat", "lon"}},
        "id": "test-lab",
        "kind": "institute",
        "topics": ["superconducting magnets"],
        "collaborations": [
            {"company": "test-co", "source": "https://example.org/news", "note": "Magnet tests"}
        ],
    }
    for key, value in changes.items():
        if value is None:
            institute.pop(key, None)
        else:
            institute[key] = value
    return {"updated": "2026-11-30", "entries": [company, institute]}


def test_institute_is_valid(schema: Any) -> None:
    assert validate(institute_data(), schema) == []
    assert validate(institute_data(collaborations=None), schema) == []


@pytest.mark.parametrize(
    ("changes", "error"),
    [
        ({"topics": None}, "missing field 'topics'"),
        ({"topics": ["magnets"]}, "topics 'magnets' unknown"),
        ({"topics": []}, "topics must list at least one topic"),
        ({"topics": "diagnostics"}, "topics must be a list"),
        (
            {"collaborations": [{"source": "https://example.org"}]},
            "collaboration missing 'company'",
        ),
        ({"collaborations": [{"company": "test-co"}]}, "collaboration missing 'source'"),
        (
            {"collaborations": [{"company": "nope", "source": "https://example.org"}]},
            "collaboration company 'nope' is not a company id",
        ),
        (
            {"collaborations": [{"company": "test-co", "source": "http://example.org"}]},
            "collaboration source 'http://example.org' is not an https URL",
        ),
        (
            {"collaborations": [{"company": ["test-co"], "source": "https://example.org"}]},
            "collaboration company '['test-co']' is not a company id",
        ),
        (
            {"collaborations": ["test-co"]},
            "collaborations must be a list of {company, source, note} objects",
        ),
        (
            {"collaborations": {"company": "test-co"}},
            "collaborations must be a list of {company, source, note} objects",
        ),
    ],
)
def test_institute_rules(schema: Any, changes: dict[str, Any], error: str) -> None:
    assert validate(institute_data(**changes), schema) == [f"Entry 'test-lab': {error}"]


def test_shipped_institutes(shipped: Any) -> None:
    institutes = [e for e in shipped["entries"] if e["kind"] == "institute"]
    assert 8 <= len(institutes) <= 12
    with_collabs = [e for e in institutes if e.get("collaborations")]
    assert len(with_collabs) >= len(institutes) // 2
    partners = Counter(c["company"] for e in with_collabs for c in e["collaborations"])
    assert max(partners.values()) >= 2, "no company with collaborations from several institutes"
