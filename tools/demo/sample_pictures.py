"""Put the showcase's made-up pictures on the Wheel, the StoryMap and the Bookshelf (demo only; owner's go, 4 Dec 2026).

usage: python3 -I tools/demo/sample_pictures.py        (run from the repo root; safe to run again)

Reads tools/demo/sample_pictures.json (one row per picture: file, Wheel slots, title, year, place, type, caption,
hero, story) and writes:
  - wheel.html     each listed person's "images" (url, title, year, caption, citation, type, hero, hh, hk);
  - storymap.html  DOCS (u, f, t, y, c, s, k, h, b, n, l, w, la, lo, sx, kd, pp, hh, hk, z, lk), and the story's
                   picture (FAMILY_LORE f) when the row names a story;
then tools/build_discoveries.py carries the story pictures to the Bookshelf.
Every picture, name, ship and record number is invented; each document carries a "SAMPLE RECORD" stamp.
The citation says so, so no visitor mistakes one for a real record."""
import json, re, sys, unicodedata
ROWS = json.load(open('tools/demo/sample_pictures.json', encoding='utf-8'))
CITE = 'Sample record made for this example family archive. The people, ship and record are fictional.'
PHOTO = 'Sample photo made for this example family archive. The people in it are fictional.'

def grab(s, name, opener):
    m = re.search(r'const ' + name + r' = ', s); assert m, name
    data, end = json.JSONDecoder().raw_decode(s[m.end():])
    return data, m.end(), m.end() + end

def put(s, a, b, data):
    return s[:a] + json.dumps(data, ensure_ascii=False) + s[b:]

w = open('wheel.html', encoding='utf-8').read()
A, a, b = grab(w, 'ANCESTORS', '{')
for p in A.values():
    p['images'] = [im for im in (p.get('images') or []) if not im.get('sample')]
for r in ROWS:
    names = [A[str(x)]['name'] for x in r['ahn']]
    for x in r['ahn']:
        A[str(x)]['images'].append({'url': r['f'], 'title': r['title'], 'year': r['year'], 'caption': r['caption'],
            'citation': PHOTO if r['photo'] else CITE, 'type': r['type'], 'hero': bool(r['hero']) and x == r['ahn'][0],
            'hh': r['title'], 'hk': ' · '.join(z for z in [r['kind'], r['year'], r['place']] if z), 'sample': 1})
w = put(w, a, b, A)
open('wheel.html', 'w', encoding='utf-8').write(w)

s = open('storymap.html', encoding='utf-8').read()
E, a, b = grab(s, 'ALL_ERAS', '[')
D, a, b = grab(s, 'DOCS', '[')
D = [d for d in D if not d.get('sample')]
def loc_tokens(place):
    return [t for t in re.split(r'[^a-zà-ÿ]+', unicodedata.normalize('NFC', place.lower())) if len(t) > 3]
for r in ROWS:
    people = [A[str(x)] for x in r['ahn']]
    branch = people[0]['branch'].lower()
    lines = sorted({p['surname'] for p in people if p.get('surname')})
    toks = loc_tokens(r['place'])
    # the StoryMap stop: same branch, a place word in common, nearest in years
    best = None
    for g, e in enumerate(E):
        if e['branch'] != branch or not any(t in e['loc'].lower() for t in toks): continue
        y = int(r['year']); gap = 0 if e['s'] <= y <= e['e'] else min(abs(y - e['s']), abs(y - e['e']))
        if best is None or gap < best[0]: best = (gap, g)
    d = {'u': r['f'], 'f': r['f'], 't': r['title'], 'y': int(r['year']), 'c': r['caption'], 's': PHOTO if r['photo'] else CITE,
         'k': r['type'], 'h': bool(r['hero']), 'b': [branch], 'n': [p['name'] for p in people],
         'l': ' '.join(lines + [p['name'].lower() for p in people]).lower(), 'w': toks,
         'sx': 'Source: ' + (PHOTO if r['photo'] else CITE), 'kd': r['year'],
         'pp': [[p['name'], p['pid']] for p in people], 'hh': r['title'],
         'hk': ' · '.join(z for z in [r['kind'], r['year'], r['place']] if z),
         'z': 1, 'lk': [branch + '|' + l for l in lines], 'sample': 1}
    if best:
        d['la'], d['lo'] = E[best[1]]['lat'], E[best[1]]['lng']
    D.append(d)
s = put(s, a, b, D)
L, a, b = grab(s, 'FAMILY_LORE', '[')
for x in L:
    if x.get('f_sample'): x['f'] = ''; x.pop('f_sample')
for r in ROWS:
    if r.get('story'):
        hit = [x for x in L if x['title'] == r['story']]; assert len(hit) == 1, r['story']
        if not hit[0].get('f'): hit[0]['f'] = r['f']; hit[0]['f_sample'] = 1
s = put(s, a, b, L)
open('storymap.html', 'w', encoding='utf-8').write(s)
print('ok: %d pictures on %d people; %d stories with a picture' % (len(ROWS), len({x for r in ROWS for x in r['ahn']}),
      sum(1 for x in L if x.get('f'))))
