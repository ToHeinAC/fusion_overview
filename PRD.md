# PRD — Fusion Map

> Template, and the spec Claude builds and reviews against. Fill it in with Claude
> (`/spec <goal>`, see [docs/HOWTO.md](docs/HOWTO.md) step 2) or by hand.
> Keep the headings. Each milestone's **Status** line is the only place for progress.

## 1. Problem & goal
There is no single view of where nuclear fusion stands in Europe: machines, private companies,
their funding and goals, and the institutes working on the hard engineering problems are spread
over dozens of websites. "Solved" is one HTML file, `web/fusion-map.html`, that shows Europe as
a map with every relevant machine and company as a dot, lists non-European players in side
columns, and ranks companies by funding. Its data is an editable JSON layer: Claude Code edits it
on request, or the user exports it, edits it by hand and imports it, and the change shows at once.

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
  that need coordinates in Europe (`map_kinds`) and the map area (`europe_bounds`). Both the page's
  import check and the Python tests read the schema block, so the rules exist once.
- **Design system:** [design-system/fusion-map/MASTER.md](design-system/fusion-map/MASTER.md)
  (data-dense dashboard, blue data and amber highlights, Fira Sans/Fira Code). Only its colors,
  fonts and spacing; web fonts from Google Fonts with system fallbacks, same layout offline.
- **Map:** inline SVG country outlines from Natural Earth 1:50m Admin-0 (public domain), generated
  once and pasted into the HTML; no generator script in the repo. Projection used for outlines and
  dots alike: `x = lon · cos(52°)`, `y = −lat`. Map area 25°W–45°E, 34°N–71°N.
- **Accessibility** ([.claude/rules/ui.md](.claude/rules/ui.md)): status never by color alone,
  text contrast ≥ 4.5:1, everything works by keyboard, errors appear next to their control.
- **Tests:** Python only (the repo gate). Pure validation in `src/app/fusion_data.py`; the tests in
  `tests/test_fusion_data.py` read the two JSON blocks out of the HTML.

### Data model (shared by all milestones)
Top level: `{"updated": "YYYY-MM-DD", "entries": [...]}`. Every entry has `id` (slug, unique),
`name`, `kind`, `region`, `country` (ISO 3166 alpha-2), `city`, `description` (one line),
`website` (https URL), `checked` (YYYY-MM-DD); optional `news_url` (https) and `sources`
(list of https URLs).

| `kind` | Extra required | Extra optional | Shown |
|---|---|---|---|
| `device` (public machine) | `approach`, `status`; `lat`/`lon` if in Europe | `operator`, `research_topics` (free text list), `milestones` | map / side column |
| `company` (VC-funded) | `approach`, `status` (of flagship), `flagship`; `lat`/`lon` (HQ) if in Europe | `funding`, `milestones` | map / side column, Companies tab |
| `investor` (VC firm) | `invests_in` (company ids); `lat`/`lon` if in Europe | — | map / side column, only with "VC firms" on |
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

Criteria marked **[test]** are pytest tests; **[eye]** are checked in the browser with a
screenshot (the `run` skill) and reported.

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
  arrives in M2.
- **Acceptance criteria:**
  - [test] The `fusion-data` and `fusion-schema` blocks parse as JSON; `validate(data, schema)`
    returns no errors for the shipped data.
  - [test] `validate` reports, by entry id: a missing required field, an unknown
    `kind`/`approach`/`status`/`region`, a duplicate `id`, a non-https URL, a malformed date, and a
    Europe entry outside 25°W–45°E / 34°N–71°N. One synthetic fixture per rule.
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
  - Below 1024 px the side columns stack below the map; nothing overlaps.
  - Web fonts unreachable: system fonts, same layout.
- **Dependencies:** design system (exists).

### M2 — Zoom and pan
- **Status:** done (verified by: [eye] in headless Chromium 2026-11-29 at 1440 and 900 px:
  wheel/button/key zoom, drag pan, clamping, limits, click vs drag, focus pan; no [test] by design)
- **Deliverable:** zoom and pan on the Europe map, so dense regions such as Munich/Garching or
  Culham/Oxford can be looked at closely. Done by changing the SVG `viewBox`, without a map library.
- **Acceptance criteria:** (UI only, no [test] criterion: nothing here is reachable from Python)
  - [eye] Mouse wheel / trackpad pinch zooms around the pointer; dragging pans; zoom range 1×–12×
    (12× ≈ 250 km wide, enough to separate Garching from central Munich).
  - [eye] Buttons "+", "−" and "Reset view" with visible labels or `aria-label`, keyboard-operable;
    with the map focused, `+`/`−` zoom and the arrow keys pan.
  - [eye] Dots, rings and diamonds keep their screen size at every zoom level; the 12 px fan-out
    from M1 is recomputed after each zoom, so close dots separate at high zoom and the fan-out
    lines disappear once they no longer overlap.
  - [eye] Clicking a dot after zooming opens the right drawer; the drawer doesn't reset the view.
- **Edge cases:**
  - Panning stops at the map area (25°W–45°E, 34°N–71°N); no empty space beyond it.
  - Zoom at 1× or 12× ignores further zoom-out/in instead of jumping.
  - A drag that ends on a dot pans and doesn't open the drawer; a click without movement opens it.
  - `prefers-reduced-motion`: zoom changes instantly, no animated transition.
  - Filters and (from M5) imports keep the current view.
- **Dependencies:** M1.

### M3 — Non-European players in the side columns
- **Status:** planned
- **Deliverable:** left column "Americas", right column "Asia & Middle East" with dot + name +
  one-line description for every `device`/`company` of those regions; seed data of 10–15 entries.
- **Acceptance criteria:**
  - [test] Non-Europe entries validate without `lat`/`lon`.
  - [eye] Each column lists its region's entries sorted by country, then name, with the same
    status shapes as the map; clicking or Enter opens the same drawer.
  - [eye] The approach checkboxes filter the side columns too.
- **Edge cases:** an empty region column shows "No entries" instead of collapsing; long names wrap
  and don't widen the column.
- **Dependencies:** M1.

### M4 — VC firms layer
- **Status:** planned
- **Deliverable:** `investor` entries (seed: the most prominent fusion investors) as diamonds on
  the map or in the side columns, behind the "VC firms" checkbox, off by default.
- **Acceptance criteria:**
  - [test] Every `invests_in` id refers to an existing `company`; an unknown id is a validation
    error.
  - [eye] With "VC firms" off no diamond is visible; on, they appear, and the legend shows the
    diamond.
  - [eye] An investor's drawer lists its portfolio companies; clicking one opens that company's
    drawer (it is shown even if its approach checkbox is off).
- **Edge cases:** an investor without coordinates in Europe goes to its region's side column.
- **Dependencies:** M1, M3.

### M5 — Export, import, saved edits
- **Status:** planned
- **Deliverable:** Export JSON, Import JSON and Reset to built-in data buttons; imported data kept
  in `localStorage` and validated in the page against `fusion-schema`.
- **Acceptance criteria:**
  - [eye] Export downloads the data currently shown as `fusion-data-YYYY-MM-DD.json`, formatted with
    two-space indentation.
  - [eye] Importing a valid file redraws map, columns and drawer at once; a banner reads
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
- **Status:** planned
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
- **Status:** planned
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
  criterion is checked with a screenshot and reported per milestone. Revisit if a UI regression
  slips through twice.
- **Outline detail when zoomed.** Natural Earth 1:50m borders look coarse at 12×. Accepted:
  dots are what matters; switch to 1:10m only for the visible area if the user finds it ugly.
- **Size of the map outlines.** Assumption: simplified Natural Earth 1:50m for the map area fits in
  about 150 KB. If the file gets sluggish, simplify further (fewer points), not a map library.
- **`localStorage` on `file://`** differs between browsers. Verify in Chrome, Firefox and Safari in
  M5; the "won't survive a reload" note covers the failure.
- **`usd_m` is a one-time conversion.** It's for ranking only and shown with "≈".

## 6. Definition of done
- [ ] M1–M7 done, each with its [test] criteria green and its [eye] criteria reported with a
      screenshot.
- [ ] `web/fusion-map.html` opens by double-click and works offline (except web fonts).
- [ ] Seed data reviewed by the user.
- [ ] README explains opening the map, Export/Edit/Import, and asking Claude Code for updates.
- [ ] Natural Earth credited in THIRD_PARTY_NOTICES.md.
- [ ] `uv run pre-commit run --all-files` passes.
