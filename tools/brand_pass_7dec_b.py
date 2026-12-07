#!/usr/bin/env python3
"""Brand pass, round 2 (Halley, 7 Dec 2026, 3:47 pm PT: "it does NOT need to say four frogs family at the top. i meant
the colors and menu items should closely resemble the direction we are going in. using v1 site map as it stands").

  1. The top strip keeps only the fictional-family note (no frog, no brand name), slim, in brand purple.
  2. Menu names follow the sitemap of record (00b v0.7, section 1 "Example family archive" and section 4):
     Wheel -> Family tree, StoryMap -> Map of moves (Calendar, Discoveries and Timeline unchanged). The home-page cards
     use the same names. Colours for the menu are in brand.css.
  3. brand.css and brand.js links carry a version, so browsers stop showing a stale brand.css (the founder's 3:47 pm
     screenshot showed the new strip with the old styles).
Idempotent; run from the repo root.
"""
import re, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
PAGES = ["index.html", "calendar.html", "discoveries.html", "storymap.html", "wheel.html",
         "add-date.html", "share.html", "404.html", "memory-hopper-trial.html"]
V = "20261207b"
NOTE = '<p class="ff-bar-note" role="note">Example family archive: all people, places and records are fictional.</p>'

for name in PAGES:
    p = ROOT / name
    s = o = p.read_text(encoding="utf-8")
    s = re.sub(r'<div class="demo-note ff-bar"><a class="ff-bar-mark" href="/">.*?</a>' + re.escape(NOTE) + '</div>',
               '<div class="demo-note ff-bar">' + NOTE + '</div>', s, flags=re.S)
    s = re.sub(r'(class="site-tab[^"]*"[^>]*>)Wheel<', r'\1<span class="ff-lg">Family tree</span><span class="ff-sm">Tree</span><', s)
    s = re.sub(r'(class="site-tab[^"]*"[^>]*>)StoryMap<', r'\1<span class="ff-lg">Map of moves</span><span class="ff-sm">Map</span><', s)
    if name == "index.html":
        s = s.replace("<h2>Wheel</h2>", "<h2>Family tree</h2>").replace('<span class="go">Open the wheel</span>', '<span class="go">Open the family tree</span>')
        s = s.replace("<h2>StoryMap</h2>", "<h2>Map of moves</h2>").replace('<span class="go">Open the StoryMap</span>', '<span class="go">Open the map</span>')
    s = re.sub(r'href="brand\.css(\?v=\w+)?"', 'href="brand.css?v=%s"' % V, s)
    s = re.sub(r'src="brand\.js(\?v=\w+)?"', 'src="brand.js?v=%s"' % V, s)
    if s != o:
        p.write_text(s, encoding="utf-8")
    print(name, "changed" if s != o else "unchanged")
