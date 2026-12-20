#!/usr/bin/env python3
"""Write moves.html: the Map of moves as a plain list, for slow connections and screen readers.

Reads DISCOVERY_MOVES and DISCOVERY_CROSSINGS from discoveries-data.js (itself built from wheel.html),
so the list can't drift from the map. No map, no tiles, no web fonts: the page stays small.
Approved by Halley, 7 Dec 2026, 3:53 pm PT (persona review: the map cost a slow-data reader ~1 MB and 20-28 s).
Run from the repository root:  python3 tools/build_moves_page.py
"""
import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
src = (ROOT / "discoveries-data.js").read_text(encoding="utf-8")


def grab(name):
    m = re.search(r"window\." + name + r"=(.*?);\s*(?:window\.|$)", src, re.S)
    return json.loads(m.group(1))


moves = grab("DISCOVERY_MOVES")      # [branch, year, miles, from, to, who, dashed]
cross = grab("DISCOVERY_CROSSINGS")  # dicts with who/from/to/yL/note
BR = {"mustermann": ("Mustermann", "#4A6FA5"), "lefaux": ("Lefaux", "#9C4A6B"),
      "vandersample": ("Vandersample", "#C08A2E"), "tresample": ("Tresample", "#3E7B5A")}
e = html.escape
FOOTER_V = re.search(r"/assets/engine/(v[0-9.]+)/ff-footer\.js", (ROOT / "index.html").read_text(encoding="utf-8")).group(1)  # shared engine version, same as every other page


def note_for(m):
    for c in cross:
        if c["who"] == m[5] and c["from"] == m[3] and c["to"] == m[4] and c.get("yL") == m[1]:
            return c.get("note", "")
    return ""


rows = []
for m in sorted(moves, key=lambda x: (x[1], x[0])):
    b, col = BR.get(m[0], (m[0].title(), "#4a4250"))
    n = note_for(m)
    miles = f"{m[2]:,} miles" if m[2] >= 1 else ""
    rows.append(
        f'<li style="--c:{col}" data-b="{e(m[0])}"><span class="y">{m[1]}</span><div><p class="w">{e(m[5])} '
        f'<span class="b">· {e(b)} branch</span></p>'
        f'<p class="r">{e(m[3])} <span aria-hidden="true">→</span><span class="sr"> to </span> {e(m[4])}'
        f'{" <span class=\"mi\">(" + miles + ", as the crow flies)</span>" if miles else ""}</p>'
        f'{"<p class=n>" + e(n) + "</p>" if n else ""}</div></li>'
    )

# a share link (?share=…) hides the moves of branches not shared (branch-share.js hides [data-b] rows; 06 F-bs-c, 13 Dec 2026)
import importlib.util as _u, os as _os
_spec = _u.spec_from_file_location("bsi", ROOT / "tools" / "branch_share_install.py"); _bsi = _u.module_from_spec(_spec); _spec.loader.exec_module(_bsi)
_cwd = _os.getcwd(); _os.chdir(ROOT)
SHARE_TAG = f'<script src="{_bsi.ENGINE}" data-branches="{_bsi.branches()}"></script>'
_os.chdir(_cwd)

page = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Moves as a list: Mustermann &amp; Vandersample Family Archive</title>
<meta name="description" content="Every move the example family made, in date order, as a light list. All people are fictional.">
<link rel="icon" href="favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="fonts/fonts.css">
{SHARE_TAG}
<!-- Written by tools/build_moves_page.py from discoveries-data.js. Do not edit by hand. -->
<style>
:root{{--ink:#2a1a2c;--muted:#4a4250;--page:#f8f5ee;--line:#e4dccf;--purple:#351f38;--lime:#cad942}}
*{{box-sizing:border-box}}
body{{margin:0;background:var(--page);color:var(--ink);font:17px/1.5 Inter,system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}}
.strip{{background:var(--purple);color:#f1e7cf;text-align:center;font-size:15px;padding:6px 12px}}
.wrap{{max-width:46rem;margin:0 auto;padding:16px 16px 40px}}
.top{{display:flex;flex-wrap:wrap;gap:8px;margin:4px 0 16px}}
.top a{{display:inline-flex;align-items:center;min-height:44px;padding:0 14px;border:1px solid var(--ink);border-radius:999px;color:var(--ink);text-decoration:none;font-weight:600;font-size:15px;background:#fff}}
.top a:focus-visible,.top a:hover{{background:var(--ink);color:#fff;outline:none}}
h1{{font:700 20px/1.3 "Playfair Display",Georgia,serif;margin:0 0 6px}}   /* brand fonts, compact title (sitewide QC 19 Dec) */
.sub{{color:var(--muted);margin:0 0 18px}}
ol{{list-style:none;margin:0;padding:0}}
li{{display:grid;grid-template-columns:3.4em 1fr;gap:10px;padding:12px 0;border-top:1px solid var(--line)}}
.y{{font-weight:700;border-left:4px solid var(--c);padding-left:8px;height:fit-content}}
p{{margin:0}}
.w{{font-weight:600}}
.b,.mi{{font-weight:400;color:var(--muted);font-size:15px}}
.n{{color:var(--muted);font-size:15px;margin-top:2px}}
.sr{{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}}
.end{{color:var(--muted);font-size:15px;margin-top:20px}}
</style>
</head>
<body>
<div class="strip">Example family archive: all people and records are fictional.</div>
<div class="wrap">
<nav class="top" aria-label="Pages">
<a href="index.html">Home</a>
<a href="storymap.html?map=1">Open the map (uses about 1 MB)</a>
<a href="wheel.html?view=list">Family tree as a list</a>
</nav>
<main>
<h1>Moves as a list</h1>
<p class="sub">{len(moves)} moves, from {min(m[1] for m in moves)} to {max(m[1] for m in moves)}, in date order. The same moves as the Map of moves, without the map.</p>
<ol>
{chr(10).join(rows)}
</ol>
<p class="end">Real towns and ports are used only as settings.</p>
</main>
</div>
<script src="/assets/engine/{FOOTER_V}/ff-footer.js" data-variant="archive" defer></script>
</body>
</html>
"""
(ROOT / "moves.html").write_text(page, encoding="utf-8")
print(f"moves.html: {len(moves)} moves, {len(page.encode())} bytes")
