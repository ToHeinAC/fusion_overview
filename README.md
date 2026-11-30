# Fusion Map

One page that shows where nuclear fusion stands worldwide, with Europe in the most detail: the
public machines, the privately funded companies, what they build and how far they are. It is a single HTML file,
[`web/fusion-map.html`](web/fusion-map.html), that opens by double-click and works offline (only the
web fonts need a network; without it the page falls back to system fonts).

## Using the map

- **World map.** It opens on the whole world; zoom in to see a region in detail.
- **Dots** mark machines (teal) and companies (magenta) at their site or headquarters. The shape gives
  the status: filled = operating, ring = under construction, dashed ring = planned, gray with a
  slash = shut down. The legend shows status as neutral shapes and kind as color squares. Dots at
  the same place fan out around it, with a thin line to the true position.
- **Click a dot** (or Tab to it and press Enter) for the detail drawer: approach, status, operator
  or flagship, milestones, links and the date the facts were checked. Esc closes it.
- **Zoom and pan:** mouse wheel or trackpad pinch, drag to pan, or the +, −, reset buttons in the
  map corner. With the map focused: `+`/`−` zoom, arrow keys pan, `0` resets.
- **Filter** by approach with the checkboxes above the map.
- **Companies tab:** every company in one table, ranked by total funding raised (largest first;
  the Funding header toggles the order). Funding shows as reported, plus "≈ $X M/B" for other
  currencies, converted once at the exchange rate of its month; undisclosed funding stays last.
  The next milestone is the earliest goal from this year on. Select a row (or Tab to the name and
  press Enter) to see the company on the map with its drawer open. Arrow keys move between tabs.
- **Research tab:** institutes without a fusion machine of their own, one section per engineering
  topic (an institute shows in each of its topics; empty topics are hidden). A card lists the
  institute's verified collaborations with companies, each with its source; select a company to
  see it on the map. A company's drawer lists the same collaborations.
- **Update the data** by asking Claude Code in this repo ("add X", "Y reached first plasma"); it
  edits the data block, records sources and the checked date, and runs the validation.
- **Edit the data yourself:** **Export JSON** downloads the data shown as
  `fusion-data-YYYY-MM-DD.json`. Edit it, then **Import JSON**: the page checks the file against
  the same rules as the Python validation and shows it at once, or rejects the whole file and lists
  the first five errors under the buttons. Imported data is kept in the browser (`localStorage`)
  across reloads; a banner says so, and **Reset to built-in data** removes it. To make an edit
  permanent for everyone, ask Claude Code to copy it into the data block.

## The European fusion landscape

As of the shipped data (updated 2026-11-28): 15 public machines and 8 companies.

| Approach | How it confines the plasma | Machines | Companies |
|---|---|---|---|
| Tokamak | Magnetic torus; part of the field comes from a current in the plasma | JET, MAST Upgrade, STEP, ITER, WEST, ASDEX Upgrade, TCV, COMPASS Upgrade, DTT, FTU, SMART | Tokamak Energy |
| Stellarator | Magnetic torus shaped entirely by twisted external coils, built for steady state | Wendelstein 7-X, TJ-II | Proxima Fusion, Gauss Fusion, Renaissance Fusion |
| Inertial (ICF) | A fuel pellet compressed and heated in nanoseconds by lasers or a projectile | Laser Mégajoule | First Light Fusion, Marvel Fusion, Focused Energy |
| Other | Alternative magnetic concepts (reversed field pinch, magnetic mirror) | RFX-mod2 | Novatron Fusion |

| Status | Entries |
|---|---|
| Operating (11) | MAST Upgrade, WEST, Laser Mégajoule, Wendelstein 7-X, ASDEX Upgrade, TCV, TJ-II, SMART; Tokamak Energy, First Light Fusion, Novatron Fusion |
| Under construction (6) | ITER, COMPASS Upgrade, DTT, RFX-mod2; Marvel Fusion, Renaissance Fusion |
| Planned (4) | STEP; Proxima Fusion, Gauss Fusion, Focused Energy |
| Shut down (2) | JET (2023), FTU |

By country: Germany 6, United Kingdom 5, France 4, Italy 3, Spain 2, Switzerland, Czechia and
Sweden 1 each. For companies the status is that of their flagship machine. Every entry links its
website and sources in the drawer; figures go stale, so check the "facts checked" date.

Outside Europe (updated 2026-11-30): 36 entries.

| Region | Public machines | Companies |
|---|---|---|
| Americas (20) | DIII-D, National Ignition Facility, NSTX-U (rebuild), Z Pulsed Power Facility, OMEGA, HSX, WHAM, SCR-1 (Costa Rica) | Commonwealth Fusion Systems, Helion, TAE Technologies, Zap Energy, General Fusion, Pacific Fusion, Type One Energy, Thea Energy, Realta Fusion, Xcimer Energy, Inertia Enterprises, Avalanche Energy |
| Asia & Middle East (16) | EAST, BEST, HL-3, JT-60SA, KSTAR, LHD (shut down 2025), QUEST, SST-1, ADITYA-U, KTM (Kazakhstan) | Energy Singularity, ENN, Startorus Fusion, Helical Fusion, OpenStar Technologies (New Zealand), nT-Tao (Israel) |

VC firms (12, off by default; tick "VC firms" to show them as diamonds): Breakthrough Energy
Ventures, Lowercarbon Capital, Khosla Ventures, Prelude Ventures, Future Ventures, Lightspeed
Venture Partners, General Catalyst (Americas); Cherry Ventures, Balderton Capital, Plural,
Earlybird, Hedosophia (Europe). A firm's drawer lists its portfolio companies, each with a source.

Research institutes (11, Research tab; updated 2026-11-30), each with its collaborations:

| Topic | Institutes |
|---|---|
| Plasma-facing materials / first wall | FZ Jülich, VTT, ORNL |
| Fuel cycle & tritium breeding | KIT, ENEA Brasimone, UKAEA LIBRTI, ORNL, SRNL |
| Superconducting magnets | KIT, PSI, MIT PSFC |
| Heating & current drive | KIT |
| Diagnostics | University of Oxford, LMU CALA |
| Theory & simulation | FZ Jülich, University of Oxford |
| Remote handling & maintenance | VTT |
| Safety & licensing | SRNL |

Most collaborations: Commonwealth Fusion Systems (MIT PSFC, UKAEA LIBRTI, SRNL), Proxima Fusion
(KIT, FZ Jülich, PSI) and Tokamak Energy (FZ Jülich, PSI, ORNL).

## Technical design

- **One self-contained file.** Markup, CSS, JavaScript, the map outlines and the data live in
  `web/fusion-map.html`. No server, no build step, no JS or CSS libraries.
- **Data layer.** `<script type="application/json" id="fusion-data">` holds the entries;
  `id="fusion-schema"` holds the allowed values, the required fields per kind and the valid
  coordinate range.
  The page and the Python validation both read the schema block, so the rules exist once; the
  page's import check is a JavaScript copy of `validate` with the same rules and messages; a test
  runs it in Node and compares the two (a few odd values such as `null` are worded differently). The data model is
  in [PRD.md §3](PRD.md#3-constraints).
- **Map.** Natural Earth 1:50m world outlines (via `world-atlas`) as inline SVG in the Equal Earth
  projection, 84°N to 58°S, split at the 180° meridian. Zoom (1×–100×) and pan only change the SVG
  `viewBox`; dots are redrawn at constant screen size and the fan-out is recomputed each time. The
  outlines make the page about 1 MB.
- **Validation.** [`src/app/fusion_data.py`](src/app/fusion_data.py) checks the data against the
  schema (required fields, allowed values, unique ids, https URLs, dates, valid coordinates,
  complete funding figures with a positive `usd_m`, and the types of the fields the page draws). [`tests/test_fusion_data.py`](tests/test_fusion_data.py) runs it on the shipped data and on
  one synthetic fixture per rule; [`tests/fixtures/import-errors.json`](tests/fixtures/import-errors.json)
  holds one error of each kind for checking the page's import by hand. UI behavior is checked in a browser, not by automated tests.
- **Design.** "Lab" palette (graphite, teal, magenta), fonts (Fira Sans, Fira Code) and spacing from
  [design-system/fusion-map/MASTER.md](design-system/fusion-map/MASTER.md). Status is never shown
  by color alone, and everything works by keyboard.

## Development

Requirements: [uv](https://docs.astral.sh/uv/) and git; uv installs Python itself.

```bash
uv sync && uv run pre-commit install     # once per clone
uv run pytest tests/test_fusion_data.py -q
uv run pre-commit run --all-files        # full gate: ruff, pyright, pytest with coverage, secret scan
```

Conventions for contributors and AI coding tools are in [AGENTS.md](AGENTS.md).

## Credits and license

Apache-2.0, see [LICENSE](LICENSE). Map outlines: [Natural Earth](https://www.naturalearthdata.com/)
(public domain). Third-party material: [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
