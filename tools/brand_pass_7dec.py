#!/usr/bin/env python3
"""Four Frogs Family brand pass on the example archive (Halley, 7 Dec 2026, 3:13 pm PT:
"take what is existing and bring it into the four frogs family brand"; simplest version, no new wireframes).

What it does to every served page (idempotent; run from the repo root):
  1. Self-hosts every third-party file (decision X2; 06 QC row 14): Google Fonts -> fonts/fonts.css,
     cdn.tailwindcss.com -> vendor/tailwind-<page>.css (compiled with Tailwind 3.4.17 from the page's own
     tailwind.config), unpkg/jsDelivr Leaflet 1.9.4 -> vendor/leaflet/, jsDelivr d3@7 -> vendor/d3.v7.min.js.
  2. Swaps the archive's green-grey neutrals for the brand's purple-tinted ones (ink, muted, lines, page cream).
     Branch colours are untouched (handbook: family archives keep their branch colours).
  3. Turns the yellow "Example family archive" strip into the brand bar: purple, frog plus "Four Frogs Family"
     (links to the brand homepage), the same fictional-family note in cream. Same height as the old strip.
Map tiles (server.arcgisonline.com) stay: a tile service can't be self-hosted as a file. Noted in the PR.
"""
import re, sys, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
PAGES = ["index.html", "calendar.html", "discoveries.html", "storymap.html", "wheel.html",
         "add-date.html", "share.html", "404.html", "memory-hopper-trial.html"]

NEUTRALS = {  # archive value -> brand value (brand tokens from fourfrogs-family.github.io/your-family/)
    "1e2421": "2a1a2c",  # ink -> frog ink
    "3c4540": "4a4250", "3d4541": "4a4250", "545e58": "4a4250", "57605b": "4a4250",  # muted -> brand muted
    "6b736e": "6a5f6d",  # light muted (darker than before, so contrast only improves)
    "f9f7f2": "f8f5ee", "faf8f4": "f8f5ee",  # parchment -> page cream
    "e5dfd3": "e4dccf", "e2ddd3": "e4dccf", "ddd6c8": "e4dccf",  # hairlines -> brand line
}

FROG = ('<svg class="ff-bar-frog" viewBox="0 0 64 62" width="24" height="23" aria-hidden="true" focusable="false">'
        '<ellipse cx="32" cy="40" rx="24" ry="17" fill="#cad942"/><circle cx="19" cy="22" r="9" fill="#cad942"/>'
        '<circle cx="45" cy="22" r="9" fill="#cad942"/><circle cx="19" cy="21" r="4" fill="#f1e7cf"/>'
        '<circle cx="45" cy="21" r="4" fill="#f1e7cf"/><circle cx="19" cy="21" r="2" fill="#2a1a2c"/>'
        '<circle cx="45" cy="21" r="2" fill="#2a1a2c"/><path d="M21 43 Q32 51 43 43" fill="none" stroke="#2a1a2c" '
        'stroke-width="2" stroke-linecap="round"/><ellipse cx="17" cy="58" rx="8" ry="4" fill="#a9b636"/>'
        '<ellipse cx="47" cy="58" rx="8" ry="4" fill="#a9b636"/></svg>')
NOTE_OLD = '<p class="demo-note" role="note">Example family archive: all people, places and records are fictional.</p>'
NOTE_NEW = ('<div class="demo-note ff-bar"><a class="ff-bar-mark" href="/">' + FROG + '<span>Four Frogs Family</span></a>'
            '<p class="ff-bar-note" role="note">Example family archive: all people, places and records are fictional.</p></div>')


def fix(name):
    p = ROOT / name
    s = o = p.read_text(encoding="utf-8")
    # 1. third-party files
    s = re.sub(r'[ \t]*<!-- Google Fonts[^>]*-->\n', '', s)
    s = re.sub(r'[ \t]*<link rel="preconnect" href="https://fonts\.(googleapis|gstatic)\.com"[^>]*>\n', '', s)
    s = re.sub(r'<link href="https://fonts\.googleapis\.com/css2\?[^"]*" rel="stylesheet" ?/?>',
               '<link rel="stylesheet" href="fonts/fonts.css" />', s)
    s = re.sub(r'<link rel="stylesheet" href="https://fonts\.googleapis\.com/css2\?[^"]*" ?/?>',
               '<link rel="stylesheet" href="fonts/fonts.css" />', s)
    page = name[:-5]
    s = re.sub(r'<script src="https://cdn\.tailwindcss\.com"></script>\s*(<script src="https://cdn\.jsdelivr\.net/npm/d3@7"></script>\s*)?'
               r'(<link rel="stylesheet" href="https://cdn\.jsdelivr\.net/npm/leaflet@1\.9\.4/dist/leaflet\.css" />\s*)?'
               r'(<script src="https://cdn\.jsdelivr\.net/npm/leaflet@1\.9\.4/dist/leaflet\.js"></script>\s*)?'
               r'<script>\s*tailwind\.config = \{.*?\n\s*\};\s*</script>',
               lambda m: ('<link rel="stylesheet" href="vendor/tailwind-%s.css" />\n  ' % page)
               + ('<script src="vendor/d3.v7.min.js"></script>\n  ' if m.group(1) else '')
               + ('<link rel="stylesheet" href="vendor/leaflet/leaflet.css" />\n  ' if m.group(2) else '')
               + ('<script src="vendor/leaflet/leaflet.js"></script>' if m.group(3) else ''), s, flags=re.S)
    s = re.sub(r'<link rel="stylesheet" href="https://unpkg\.com/leaflet@1\.9\.4/dist/leaflet\.css"[^>]*/>',
               '<link rel="stylesheet" href="vendor/leaflet/leaflet.css" />', s)
    s = re.sub(r'<script src="https://unpkg\.com/leaflet@1\.9\.4/dist/leaflet\.js"[^>]*></script>',
               '<script src="vendor/leaflet/leaflet.js"></script>', s)
    s = s.replace('<!-- Tailwind CSS -->', '<!-- Tailwind (compiled, self-hosted) -->')
    # 2. neutrals
    for a, b in NEUTRALS.items():
        s = re.sub('#' + a + r'\b', '#' + b, s, flags=re.I)
    # 3. brand bar
    s = s.replace(NOTE_OLD, NOTE_NEW)
    if s != o:
        p.write_text(s, encoding="utf-8")
    left = re.findall(r'https?://(?:fonts\.googleapis|fonts\.gstatic|cdn\.tailwindcss|cdn\.jsdelivr|unpkg)\.[a-z]+', s)
    print(name, "changed" if s != o else "unchanged", "| third-party left:", sorted(set(left)) or "none")


if __name__ == "__main__":
    for n in PAGES:
        fix(n)
