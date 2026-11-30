# PRD — Fusion Map

> Template, and the spec Claude builds and reviews against. Fill it in with Claude
> (`/spec <goal>`, see [docs/HOWTO.md](docs/HOWTO.md) step 2) or by hand.
> Keep the headings. Each milestone's **Status** line is the only place for progress.

## 1. Problem & goal
There is no single view of where nuclear fusion stands, in Europe and worldwide: machines,
private companies, their funding and goals, and the institutes working on the hard engineering
problems are spread over dozens of websites. "Solved" is one HTML file, `web/fusion-map.html`,
that shows the world as a zoomable map with every relevant machine and company as a dot (Europe in
the most detail), and ranks companies by funding. Its data is an editable JSON layer: Claude Code
edits it on request, or the user exports it, edits it by hand and imports it, and the change shows
at once.

## 2. Non-goals
- Live data, scraping, automatic updates, or a news feed (links to official news pages only).
- Clustering numbers, preset region buttons, name labels on the map, or lines between
  investors and companies.
- Phone optimization (below 1024 px the layout only stacks; see M1).
- Live exchange rates, funding totals, or tracking whether milestones slipped.
- Filters beyond the five category checkboxes (no status, country or funding-range filter).
- Institutes as dots on the map; investors with funding amounts of their own.
- A server, a build step, hosting, or JS/CSS libraries. No embedded font files.
- Automated browser tests (Playwright etc.). UI behavior is checked by eye (see §5).
- Languages other than English.

## 3. Constraints
- **One self-contained file:** `web/fusion-map.html` holds markup, CSS, JS, the map outlines and
  the data. It works when opened by double-click (`file://`), with no network except fonts.
- **Data layer:** `<script type="application/json" id="fusion-data">` holds the entries;
  `<script type="application/json" id="fusion-schema">` holds the allowed values (`kind`,
  `approach`, `status`, `region`, `topics`), the required fields per kind (`required`), the kinds
  that need coordinates (`map_kinds`) and the valid coordinate range (`map_bounds`). Both the page's
  import check and the Python tests read the schema block, so the rules exist once.
- **Design system:** [design-system/fusion-map/MASTER.md](design-system/fusion-map/MASTER.md)
  (data-dense dashboard, "Lab" palette: graphite text, teal machines, magenta companies;
  Fira Sans/Fira Code). Only its colors,
  fonts and spacing; web fonts from Google Fonts with system fallbacks, same layout offline.
- **Map:** inline SVG world outlines from Natural Earth 1:50m Admin-0 (public domain, via the
  `world-atlas` package), split at the 180° meridian, generated once and pasted into the HTML; no
  generator script in the repo. Projection for outlines and dots alike: Equal Earth (formula in the
  page). Map area: the whole world from 84°N to 58°S (no Antarctica).
- **Accessibility** ([.claude/rules/ui.md](.claude/rules/ui.md)): status never by color alone,
  text contrast ≥ 4.5:1, everything works by keyboard, errors appear next to their control.
- **Tests:** Python only (the repo gate). Pure validation in `src/app/fusion_data.py`; the tests in
  `tests/test_fusion_data.py` read the two JSON blocks out of the HTML. One test runs the page's
  import check in Node and compares it with `validate` (skipped where Node is missing; user's
  choice, 2026-11-30).

### Data model (shared by all milestones)
Top level: `{"updated": "YYYY-MM-DD", "entries": [...]}`. Every entry has `id` (slug, unique),
`name`, `kind`, `region`, `country` (ISO 3166 alpha-2), `city`, `description` (one line),
`website` (https URL), `checked` (YYYY-MM-DD); optional `news_url` (https) and `sources`
(list of https URLs).

| `kind` | Extra required | Extra optional | Shown |
|---|---|---|---|
| `device` (public machine) | `approach`, `status`, `lat`/`lon` | `operator`, `research_topics` (free text list), `milestones` | map |
| `company` (VC-funded) | `approach`, `status` (of flagship), `flagship`, `lat`/`lon` (flagship site if known, else HQ) | `funding`, `milestones` | map, Companies tab |
| `investor` (VC firm) | `invests_in` (company ids), `lat`/`lon` | — | map, only with "VC firms" on |
| `institute` (no own machine) | `topics` (from schema list) | `collaborations` | Research tab only |

- `approach`: `tokamak` · `stellarator` · `icf` · `other`. `status`: `operating` ·
  `under-construction` · `planned` · `shut-down`. `region`: `europe` · `americas` ·
  `asia-middle-east` (Asia, Middle East incl. Turkey and Israel, Oceania, Africa).
- `funding`: `{amount, currency, unit: "M"|"B", as_of: "YYYY-MM", note?, usd_m}`. `usd_m` is the
  amount in millions of USD at the exchange rate of the `as_of` date, filled in once by Claude Code.
- `milestones`: `[{year, goal}]`, targets only.
- `collaborations`: `[{company: <company id>, source: <https URL>, note}]`. The source is what
  makes it verified.
- Topics (`fusion-schema`): plasma-facing materials / first wall · fuel cycle & tritium breeding ·
  superconducting magnets · heating & current drive · diagnostics · theory & simulation ·
  remote handling & maintenance · safety & licensing.

## 4. Milestones

Criteria marked **[test]** are pytest tests; **[eye]** are checked by eye in the browser and
reported (a screenshot via the `run` skill, or the user's report; user's choice, 2026-11-30).

### M1 — Europe map with machines and companies
- **Status:** done (verified by: `tests/test_fusion_data.py`; [eye] checked in headless Chrome
  2026-11-28; seed data reviewed by the user 2026-11-29)
  <!-- planned | in progress | done (verified by: <tests>) -->
- **Deliverable:** `web/fusion-map.html` with the tab bar (Map active; Companies and Research
  disabled until M6/M7), the Europe SVG map, dots for every `device` and `company` with
  `region: "europe"`, legend, detail drawer, the four approach checkboxes; seed data of 20–30
  European entries researched from public sources; `src/app/fusion_data.py` and its tests.
  Layout (chosen):
  ```
  ┌ Fusion Map ── [Map] Companies  Research ──── [Import][Export] ┐
  │ ☑Tokamak ☑Stellarator ☑ICF ☑Other ☐VC firms                  │
  ├──────────┬──────────────────────────────┬──────────────────────┤
  │ AMERICAS │        EUROPE (SVG)          │ ASIA & MIDDLE EAST ┌───────────┐
  │ ● SPARC  │      ·  ●      ○             │ ● EAST         │ W7-X      │
  │   CFS…   │   ●   ◌   ●●●                │   ASIPP…       │ Stellarat.│
  │ ○ Helion │        ●    ◇                │ ○ JT-60SA      │ operating │
  │   …      │     ○      ●                 │   …            │ IPP …     │
  │          ├──────────────────────────────┤                │ Website ↗ │
  │          │ ● operating ○ constr ◌ planned ◇ VC │         └───────────┘
  └──────────┴──────────────────────────────┴──────────────────────┘
  ```
  Side columns, Import/Export and "VC firms" stay empty or disabled until M3–M5; zoom
  arrives in M2. (M3 later replaced the Europe map and side columns with a world map.)
- **Acceptance criteria:**
  - [test] The `fusion-data` and `fusion-schema` blocks parse as JSON; `validate(data, schema)`
    returns no errors for the shipped data.
  - [test] `validate` reports, by entry id: a missing required field, an unknown
    `kind`/`approach`/`status`/`region`, a duplicate `id`, a non-https URL, a malformed date, and a
    Europe entry outside 25°W–45°E / 34°N–71°N (superseded by M3: every map entry needs a
    position on the visible world map). One synthetic fixture per rule.
  - [test] Every shipped entry has `website` and `checked`.
  - [eye] Each European device/company appears as one dot at its coordinates; status is shown by
    shape: operating = filled circle, under construction = ring, planned = dashed ring, shut down =
    gray filled circle with a white slash; the legend explains all four.
  - [eye] Hover shows the name; click, or Tab to the dot and Enter/Space, opens the right drawer
    with name, kind (companies with a "private" badge), approach, status, city/country,
    description, operator and research topics (devices), flagship and milestones, and links
    (website, news, sources; open in a new tab) and the "checked" date. Esc or ✕ closes it and
    focus returns to the dot.
  - [eye] Unchecking an approach hides its dots and their entries; re-checking shows them.
- **Edge cases:**
  - Dots closer than 12 px (Culham, Garching/Munich) fan out in a small circle around their shared
    point with a thin line to the true position; each stays clickable.
  - An entry without optional fields shows no empty label in the drawer ("not disclosed" only for
    funding, from M6).
  - Opening another dot while the drawer is open replaces its content.
  - Below 1024 px the side columns stack below the map; nothing overlaps. (Superseded by M3: no
    side columns; the map takes the full width.)
  - Web fonts unreachable: system fonts, same layout.
- **Dependencies:** design system (exists).

### M2 — Zoom and pan
- **Status:** done (verified by: [eye] in headless Chromium 2026-11-29 at 1440 and 900 px:
  wheel/button/key zoom, drag pan, clamping, limits, click vs drag, focus pan; no [test] by design)
- **Deliverable:** zoom and pan on the Europe map, so dense regions such as Munich/Garching or
  Culham/Oxford can be looked at closely. Done by changing the SVG `viewBox`, without a map library.
- **Acceptance criteria:** (UI only, no [test] criterion: nothing here is reachable from Python)
  - [eye] Mouse wheel / trackpad pinch zooms around the pointer; dragging pans; zoom range 1×–12×
    (12× ≈ 250 km wide, enough to separate Garching from central Munich). M3 raised the range to
    1×–100× for the world map.
  - [eye] Buttons "+", "−" and "Reset view" with visible labels or `aria-label`, keyboard-operable;
    with the map focused, `+`/`−` zoom and the arrow keys pan.
  - [eye] Dots, rings and diamonds keep their screen size at every zoom level; the 12 px fan-out
    from M1 is recomputed after each zoom, so close dots separate at high zoom and the fan-out
    lines disappear once they no longer overlap.
  - [eye] Clicking a dot after zooming opens the right drawer; the drawer doesn't reset the view.
- **Edge cases:**
  - Panning stops at the map area (25°W–45°E, 34°N–71°N); no empty space beyond it. (Since M3:
    the world map area, 84°N–58°S.)
  - Zoom at 1× or 12× ignores further zoom-out/in instead of jumping. (Since M3: 1× or 100×.)
  - A drag that ends on a dot pans and doesn't open the drawer; a click without movement opens it.
  - `prefers-reduced-motion`: zoom changes instantly, no animated transition.
  - Filters and (from M5) imports keep the current view.
- **Dependencies:** M1.

### M3 — World map with all players
- **Status:** done (verified by: `tests/test_fusion_data.py`; [eye] checked in headless Chromium
  2026-11-30 at 1440 and 900 px; seed data reviewed by the user 2026-11-30)
- **Deliverable:** the Europe map and side columns are replaced by one world map (user's choice,
  2026-11-30) in the "Lab" palette; seed data of 25–40 public machines and companies outside
  Europe (at least 10 each in the Americas and in Asia & Middle East), each with coordinates and
  researched from public sources (scope widened by the user on 2026-11-30). Institutes stay in M7,
  investors in M4, funding figures in M6.
- **Acceptance criteria:**
  - [test] Every `device`, `company` and `investor` needs `lat`/`lon` in any region; a missing
    one, or a position off the visible map (outside −180…180 / 58°S–84°N), is a validation
    error.
  - [test] The shipped data has 25–40 non-European devices/companies, at least 10 in each
    non-European region, each with coordinates.
  - [eye] The page opens on the whole world; every device/company is one dot with the M1 shapes,
    drawer and filters; zoom goes from 1× to 100× (≈ 320 km wide at Munich).
  - [eye] The legend gives each meaning one symbol: status as neutral shapes, kind as color
    swatches (teal public machine, magenta company).
  - [eye] Text contrast ≥ 4.5:1; teal and magenta stay apart under simulated color blindness.
- **Edge cases:** polygons that cross the 180° meridian (Russia, Fiji) are split, so no lines run
  across the map; dots closer than 12 px fan out as in M1, also at world zoom; below 1024 px the
  map takes the full width.
- **Dependencies:** M1, M2.

### M4 — VC firms layer
- **Status:** done (verified by: `tests/test_fusion_data.py`; [eye] checked in the browser by
  the user 2026-11-30; seed data accepted by the user 2026-11-30)
- **Deliverable:** `investor` entries (seed: the most prominent fusion investors) as diamonds on
  the map, behind the "VC firms" checkbox, off by default.
- **Acceptance criteria:**
  - [test] Every `invests_in` id refers to an existing `company`; an unknown id is a validation
    error.
  - [eye] With "VC firms" off no diamond is visible; on, they appear, and the legend shows the
    diamond.
  - [eye] An investor's drawer lists its portfolio companies; clicking one opens that company's
    drawer (it is shown even if its approach checkbox is off).
- **Edge cases:** an investor in the same city as a company fans out with it like any other dot.
- **Dependencies:** M1, M3.

### M5 — Export, import, saved edits
- **Status:** done (verified by: `tests/test_fusion_data.py`; page check gives the same
  messages as `validate` on the fixture, run in Node 2026-11-30; [eye] checked in the browser by
  the user 2026-11-30)
- **Deliverable:** Export JSON, Import JSON and Reset to built-in data buttons; imported data kept
  in `localStorage` and validated in the page against `fusion-schema`.
- **Acceptance criteria:**
  - [eye] Export downloads the data currently shown as `fusion-data-YYYY-MM-DD.json`, formatted with
    two-space indentation.
  - [eye] Importing a valid file redraws map and drawer at once; a banner reads
    "Showing imported data (updated <date>)" and stays after a reload.
  - [eye] Reset removes the saved data and shows the built-in data; the banner disappears.
  - [test] The page's import check and `validate` agree: a fixture file with one error of each kind
    is rejected by `validate` (the page check is verified by eye with the same file).
- **Edge cases:**
  - Invalid JSON, missing fields or unknown values: the whole file is rejected, the first five
    errors appear next to the Import button (e.g. "Entry 'wendelstein-7x': status 'running'
    unknown"), the current data stays.
  - `localStorage` unavailable or full: import still shows the data, with a note that it won't
    survive a reload.
  - Saved data that no longer validates (schema changed): ignored, built-in data shown, note
    offered with Reset.
- **Dependencies:** M1.

### M6 — Companies tab with funding ranking
- **Status:** done (verified by: `tests/test_fusion_data.py`; [eye] checked in the browser by
  the user 2026-11-30; funding seed data accepted by the user 2026-11-30)
- **Deliverable:** Companies tab with a table of all `company` entries from every region.
  Layout (chosen):
  ```
  ┌ Fusion Map ── Map [Companies] Research ──────────────────────────────────┐
  │ Company        Country  Approach     Funding ▼        As of    Next milestone │
  ├───────────────────────────────────────────────────────────────────────────┤
  │ CFS            US       Tokamak      $2.9B            2025-08  2027 …         │
  │ Proxima Fusion DE       Stellarator  €130M ≈ $140M    2025-06  2031 Alpha     │
  │ Gauss Fusion   DE       Stellarator  not disclosed    —        …              │
  └───────────────────────────────────────────────────────────────────────────┘
  ```
  (Figures in the sketch are placeholders, not data.)
- **Acceptance criteria:**
  - [test] Every `funding` has `amount`, `currency`, `unit`, `as_of` and a positive `usd_m`.
  - [eye] Default sort is funding descending by `usd_m`; clicking the Funding header (button,
    keyboard-operable, `aria-sort` set) toggles ascending/descending.
  - [eye] Funding shows as reported plus "≈ $X M/B" when the currency isn't USD; companies
    without `funding` show "not disclosed" and stay last in both directions.
  - [eye] Next milestone = the earliest milestone with `year` ≥ the current year, else "—".
  - [eye] Clicking a row (or Enter) switches to the Map tab and opens that company's drawer.
- **Edge cases:** equal `usd_m` sorts by name; the drawer from M1 now shows funding too.
- **Dependencies:** M1 (M3 for non-European rows).

### M7 — Research tab with institutes and collaborations
- **Status:** done (verified by: `tests/test_fusion_data.py`, incl. the page check against
  `validate` in Node; [eye] checked in the browser by the user 2026-11-30; institute seed data
  accepted by the user 2026-11-30)
- **Deliverable:** Research tab with one section per schema topic and institute cards in it; seed
  data of about 10 institutes without their own machine (e.g. FZ Jülich, KIT, ENEA, UKAEA
  facilities) with verified collaborations.
  Layout (chosen):
  ```
  ┌ Fusion Map ── Map  Companies [Research] ─────────────────┐
  │ PLASMA-FACING MATERIALS / FIRST WALL                     │
  │ ┌──────────────────┐ ┌──────────────────┐                │
  │ │ FZ Jülich (DE)   │ │ KIT (DE)         │                │
  │ │ description …    │ │ Collab: Proxima  │                │
  │ │ Website ↗ News ↗ │ │   – Source ↗     │                │
  │ └──────────────────┘ └──────────────────┘                │
  │ FUEL CYCLE & TRITIUM BREEDING                            │
  │ ┌──────────────────┐ …                                   │
  └──────────────────────────────────────────────────────────┘
  ```
- **Acceptance criteria:**
  - [test] Every `topics` value is in the schema list; every collaboration has an existing
    company id and an https `source`; missing either is a validation error.
  - [eye] An institute appears in the section of each of its topics; sections without institutes
    are hidden.
  - [eye] A collaboration shows on the institute card and in the company's drawer
    ("Collaborations: KIT – source ↗"); clicking the company name opens it on the Map tab.
- **Edge cases:** an institute with no collaborations shows none (no empty heading); a company with
  collaborations from several institutes lists all of them.
- **Dependencies:** M1, M6 (for the tab bar being complete).

## 5. Open risks & assumptions
- **Facts go stale or are wrong** (funding, status, dates). Mitigation: every entry has `website`,
  `checked` and, for figures, `sources`; Claude Code researches each entry from public sources and
  the user reviews the seed data before a milestone is marked done.
- **UI behavior has no automated test** (user's choice, no Playwright). Mitigation: each [eye]
  criterion is checked by eye and reported per milestone (screenshot or the user's report). Revisit if a UI regression
  slips through twice.
- **Outline detail when zoomed.** Natural Earth 1:50m borders look coarse at 100×. Accepted:
  dots are what matters; switch to 1:10m only for the visible area if the user finds it ugly.
- **Size of the map outlines.** The world outlines at 1:50m make the page about 1 MB (the Europe
  map was about 150 KB). Not measured for speed yet; if the file gets sluggish,
  simplify further (fewer points, drop small islands), not a map library.
- **`localStorage` on `file://`** differs between browsers. Verify in Chrome, Firefox and Safari in
  M5; the "won't survive a reload" note covers the failure.
- **`usd_m` is a one-time conversion.** It's for ranking only and shown with "≈".

## 6. Definition of done
- [x] M1–M7 done, each with its [test] criteria green and its [eye] criteria checked by eye and
      reported (screenshot or the user's report).
- [x] `web/fusion-map.html` opens by double-click and works offline (except web fonts).
- [x] Seed data reviewed by the user.
- [x] README explains opening the map, Export/Edit/Import, and asking Claude Code for updates.
- [x] Natural Earth credited in THIRD_PARTY_NOTICES.md.
- [x] `uv run pre-commit run --all-files` passes.
