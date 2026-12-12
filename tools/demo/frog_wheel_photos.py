"""Family Wheel: swap the human-faced sample photos for the frog-family photos (Halley, 11 Dec 2026).

usage: python3 -I tools/demo/frog_wheel_photos.py        (run from the repo root; safe to run again)

Reads tools/demo/frog_wheel_photos.json (one row per photo: file, Wheel slots, title, year, place, caption, hero)
and rewrites each person's "images" in wheel.html:
  - removes every sample PHOTO (the made-up pictures of people); sample RECORDS (documents) stay,
    except those in HUMAN_FACE_RECORDS (a record that shows a human face);
  - adds the frog photos from the json, labelled as sample photos of fictional people.
Only wheel.html changes. The StoryMap and the Bookshelf keep their pictures until someone swaps those too.
If tools/demo/sample_pictures.py is ever run again it puts the human photos back on the Wheel: run this after it.
Every frog photo is synthetic fiction; the JPEG's ImageDescription says so too."""
import json

ROWS = json.load(open('tools/demo/frog_wheel_photos.json', encoding='utf-8'))
PHOTO = 'Sample photo made for this example family archive. The people in it are fictional.'
# Sample records whose picture shows a human face: kept off the Wheel until a frog version exists (06 QA F-31a, 12 Dec 2026).
HUMAN_FACE_RECORDS = {'P400_Tresample_employee-card_1943.jpg'}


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
print('frog photos placed:', sum(len(r['ahn']) for r in ROWS))
