"""Family Wheel: swap the human-faced sample photos for the frog-family photos (Halley, 11 Dec 2026).

usage: python3 -I tools/demo/frog_wheel_photos.py        (run from the repo root; safe to run again)

Reads tools/demo/frog_wheel_photos.json (one row per photo: file, Wheel slots, title, year, place, caption, hero)
and rewrites each person's "images" in wheel.html:
  - removes every sample PHOTO (the made-up pictures of people); sample RECORDS (documents) stay,
    except those in HUMAN_FACE_RECORDS (a record that shows a human face);
  - adds the frog photos from the json, labelled as sample photos of fictional people.
It also swaps the same photos in storymap.html (DOCS, used by the StoryMap and Timeline, and the story pictures in
FAMILY_LORE, per STORY_PICTURES below); then run tools/build_discoveries.py to carry the story pictures to Discoveries
and the Bookshelf (follow-up to 06 QA on PR 31, 12 Dec 2026).
If tools/demo/sample_pictures.py is ever run again it puts the human photos back on the Wheel: run this after it.
Every frog photo is synthetic fiction; the JPEG's ImageDescription says so too."""
import json, re, unicodedata

ROWS = json.load(open('tools/demo/frog_wheel_photos.json', encoding='utf-8'))
PHOTO = 'Sample photo made for this example family archive.'
# Sample records whose picture shows a human face: kept off the Wheel until a frog version exists (06 QA F-31a, 12 Dec 2026).
HUMAN_FACE_RECORDS = {'img-f3edp27cgx.jpg'}


def grab(s, name):
    i = s.index('const ' + name + ' = ') + len('const ' + name + ' = ')
    data, end = json.JSONDecoder().raw_decode(s[i:])
    return data, i, i + end


w = open('wheel.html', encoding='utf-8').read()
A, a, b = grab(w, 'ANCESTORS')
for p in A.values():
    p['images'] = [im for im in (p.get('images') or []) 
                   if not (im.get('sample') and (im.get('citation') == PHOTO or im.get('url') in HUMAN_FACE_RECORDS))]
for r in ROWS:
    for x in r['ahn']:
        A[str(x)]['images'].append({
            'url': r['f'], 'title': r['title'], 'year': r['year'], 'caption': r['caption'], 'citation': PHOTO,
            'type': 'Family Photo' if len(r['ahn']) > 1 else 'Portrait',
            'hero': bool(r['hero']) and x == r['ahn'][0], 'hh': r['title'],
            'hk': ' · '.join(z for z in ['Photo', r['year'], r['place']] if z), 'sample': 1, 'frog': 1})
w = w[:a] + json.dumps(A, ensure_ascii=False) + w[b:]
open('wheel.html', 'w', encoding='utf-8').write(w)

# ---- StoryMap / Timeline (DOCS) and story pictures (FAMILY_LORE) ----
STORY_PICTURES = {  # story title -> frog photo that replaces its human sample photo
    'Apples instead of cotton': 'img-p6p5yr9q7v.jpg',
    'The round trip that took seven years': 'img-ch7ej5zfnu.jpg',
    'Twenty minutes apart': 'img-jz7kvmein4.jpg',
    'A pasty in every lunch pail': 'img-ryn3h7w85q.jpg',
    'The switchboard and the machinist': 'img-f2qrhvvimu.jpg',
}
FROG = {r['f'] for r in ROWS}


def gone(u, s_):
    return s_ == PHOTO or u in HUMAN_FACE_RECORDS


def loc_tokens(place):
    return [t for t in re.split(r'[^a-zà-ÿ]+', unicodedata.normalize('NFC', place.lower())) if len(t) > 3]


s = open('storymap.html', encoding='utf-8').read()
E, _, _ = grab(s, 'ALL_ERAS')
D, a, b = grab(s, 'DOCS')
D = [d for d in D if not (d.get('sample') and (gone(d['u'], d.get('s')) or d['u'] in FROG))]
for r in ROWS:
    people = [A[str(x)] for x in r['ahn']]
    branch = people[0]['branch'].lower()
    lines = sorted({p['surname'] for p in people if p.get('surname')})
    toks = loc_tokens(r['place'])
    y = int(re.search(r'\d{4}', r['year']).group())
    best = None
    for g, e in enumerate(E):
        if e['branch'] != branch or not any(t in e['loc'].lower() for t in toks): continue
        gap = 0 if e['s'] <= y <= e['e'] else min(abs(y - e['s']), abs(y - e['e']))
        if best is None or gap < best[0]: best = (gap, g)
    hk = ' · '.join(z for z in ['Photo', r['year'], r['place']] if z)
    d = {'u': r['f'], 'f': r['f'], 't': r['title'], 'y': y, 'c': r['caption'], 's': PHOTO,
         'k': 'Family Photo' if len(r['ahn']) > 1 else 'Portrait', 'h': bool(r['hero']), 'b': [branch],
         'n': [p['name'] for p in people], 'l': ' '.join(lines + [p['name'].lower() for p in people]).lower(),
         'w': toks, 'sx': 'Source: ' + PHOTO, 'kd': r['year'], 'pp': [[p['name'], p['pid']] for p in people],
         'hh': r['title'], 'hk': hk, 'z': 1, 'lk': [branch + '|' + l for l in lines], 'sample': 1, 'frog': 1}
    # A known town in the master Places sheet takes precedence over regional matches.
    if 'lat' in r and 'lng' in r:
        d['la'], d['lo'] = r['lat'], r['lng']
    elif best:
        d['la'], d['lo'] = E[best[1]]['lat'], E[best[1]]['lng']
    D.append(d)
s = s[:a] + json.dumps(D, ensure_ascii=False) + s[b:]
L, a, b = grab(s, 'FAMILY_LORE')
for x in L:
    if x['title'] in STORY_PICTURES:
        assert STORY_PICTURES[x['title']] in FROG, x['title']
        x['f'] = STORY_PICTURES[x['title']]; x['f_sample'] = 1
s = s[:a] + json.dumps(L, ensure_ascii=False) + s[b:]
open('storymap.html', 'w', encoding='utf-8').write(s)
print('storymap docs:', len(D), '(frog photos %d)' % sum(1 for d in D if d.get('frog')))
print('frog photos placed:', sum(len(r['ahn']) for r in ROWS))
