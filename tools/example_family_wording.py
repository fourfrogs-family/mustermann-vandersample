#!/usr/bin/env python3
"""Public wording: the showcase is the example family archive (founder call 5 Dec, about 4:02 pm; "go 4", 6 Dec, 2:11 am;
claude/rules-proposed-showcase-naming.md). "Demo" is kept for the future demo for genealogists. Class names, ids and code
comments are left alone. Safe to run again. Run from the repo root:  python3 -I tools/example_family_wording.py"""
import glob, os
MAP = [
    ('Demo archive: all people, places and records are fictional.', 'Example family archive: all people, places and records are fictional.'),
    ('made for this demo archive', 'made for this example family archive'),
    ('Fictional demo record:', 'Sample record made for this example family archive.'),  # 12 Dec 2026: fewer 'fictional' lines (founder)
    ('Fictional (demo)', 'Fictional (example)'),
    ('the oldest person in the demo family.', 'the oldest person in the example family.'),
    ('a sample archive where every person is made up', 'an example family archive where every person is made up'),
    ('A sample family archive with a fictional family', 'An example family archive with a fictional family'),
    ('This is a sample archive, so this form', 'This is an example family archive, so this form'),
    ('(a fictional sample family)', '(a fictional example family)'),
    ('>See an example archive<', '>See an example family archive<'),
    ('>See the sample archive<', '>See an example family archive<'),
    ('A sample archive for a made-up family', 'An example family archive for a made-up family'),
    ('The sample family is complete:', 'The example family is complete:'),
    ('This is a sample archive, so nothing was sent', 'This is an example family archive, so nothing was sent'),
    ("No ship is named in this demo family's (fictional) records", "No ship is named in this example family's (fictional) records"),
    ('<title>Sample family archive</title>', '<title>Example family archive</title>'),
    ('Opening the sample family archive', 'Opening the example family archive'),
    ('beside a sample family wheel', 'beside an example family wheel'),
    ('open the sample family archive', 'open the example family archive'),
    ('A family wheel from the sample archive:', 'A family wheel from the example family archive:'),
]
files = [f for f in glob.glob('**/*', recursive=True) if f.endswith(('.html', '.js', '.json', '.py'))
         and not f.startswith(('tools/a11y', '.git')) and os.path.isfile(f) and not f.endswith('example_family_wording.py')]
tot = 0
for f in sorted(files):
    s = open(f, encoding='utf-8', errors='surrogateescape').read(); n = s; c = 0
    for a, b in MAP:
        c += n.count(a); n = n.replace(a, b)
    if n != s:
        open(f, 'w', encoding='utf-8', errors='surrogateescape').write(n); print(f'{f}: {c}'); tot += c
print('replacements:', tot)
