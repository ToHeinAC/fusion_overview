# Third-party notices

Code or text copied into this repository from other projects, with source and license. Dependencies
installed through `uv` are not listed here; their licenses ship with the packages. The pinned
commit of each vendored skill is in [.claude/skills.toml](.claude/skills.toml).

## Matt Pocock's skills
- Used in: `.claude/skills/grilling`, `grill-me`, `handoff`, `tdd`, `codebase-design`,
  `diagnosing-bugs`
- Source: https://github.com/mattpocock/skills
- License: MIT, Copyright (c) 2026 Matt Pocock

## Superpowers
- Used in: `.claude/skills/receiving-code-review`
- Source: https://github.com/obra/superpowers
- License: MIT, Copyright (c) 2025 Jesse Vincent

## Ponytail
- Used in: `.claude/skills/ponytail`, `ponytail-review`, `ponytail-audit`; the rules under
  "Smallest change" in `AGENTS.md` are condensed from `skills/ponytail/SKILL.md`
- Source: https://github.com/DietrichGebert/ponytail
- License: MIT, Copyright (c) 2026 DietrichGebert

## UI UX Pro Max
- Used in: `.claude/skills/ui-ux-pro-max`
- Source: https://github.com/nextlevelbuilder/ui-ux-pro-max-skill
- License: MIT, Copyright (c) 2024 Next Level Builder

## Natural Earth
- Used in: `web/fusion-map.html`, the country outlines of the world map (1:50m Admin-0
  countries, without Antarctica, split at the 180° meridian)
- Source: https://www.naturalearthdata.com
- License: public domain

## world-atlas
- Used in: `web/fusion-map.html`, the TopoJSON packaging of the Natural Earth outlines above
  (`countries-50m.json`, version 2.0.2), converted once to SVG paths
- Source: https://github.com/topojson/world-atlas
- License: ISC, Copyright 2013-2019 Michael Bostock

## MIT License text

Applies to each MIT-licensed source above, with its copyright line:

```
Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

## ISC License text (world-atlas)

```
Copyright 2013-2019 Michael Bostock

Permission to use, copy, modify, and/or distribute this software for any purpose
with or without fee is hereby granted, provided that the above copyright notice
and this permission notice appear in all copies.

THE SOFTWARE IS PROVIDED "AS IS" AND THE AUTHOR DISCLAIMS ALL WARRANTIES WITH
REGARD TO THIS SOFTWARE INCLUDING ALL IMPLIED WARRANTIES OF MERCHANTABILITY AND
FITNESS. IN NO EVENT SHALL THE AUTHOR BE LIABLE FOR ANY SPECIAL, DIRECT,
INDIRECT, OR CONSEQUENTIAL DAMAGES OR ANY DAMAGES WHATSOEVER RESULTING FROM LOSS
OF USE, DATA OR PROFITS, WHETHER IN AN ACTION OF CONTRACT, NEGLIGENCE OR OTHER
TORTIOUS ACTION, ARISING OUT OF OR IN CONNECTION WITH THE USE OR PERFORMANCE OF
THIS SOFTWARE.
```
