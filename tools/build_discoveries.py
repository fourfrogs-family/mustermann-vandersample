#!/usr/bin/env python3
"""Build discoveries-data.js for discoveries.html from data the site already publishes.

Run from the repo root after the Wheel's people or dates change:

    python3 -I tools/build_discoveries.py --dry-run
    python3 -I tools/build_discoveries.py

It reads ANCESTORS from wheel.html (already masked for privacy) and FAMILY_LORE
and the moves and sea routes from storymap.html (the stories and crossings
already shown there), and never the Master Sheet, so nothing private can reach
the page through it. Needs node (to read the StoryMap's data) and
tools/discoveries_land.json (the coastline; see tools/discoveries_land.js).

Left out, always:
  - anyone the Wheel marks private;
  - anyone who may be living: no death date and born within the last 110 years
    (or no death date and in generations 1 to 3 with no birth year).
Each person is written once, even when they sit on the Wheel twice.

"u" is how sure the person's place in the family tree is. The Wheel's rating on
a person describes the link from that person up to their parents, so a person's
own place rests on the ratings of everyone between them and the centre of the
Wheel. "u" is the weakest of those: '' proven, 'probable' or 'unproven'
(Working Theory and Educated Guess both count as unproven). Someone who sits on
the Wheel twice gets the stronger of the two paths.

Dates are parsed into {y, m, d, q}; q says how exact the record is:
  ''  as exact as given (day, month or year only, see m and d)
  'c' about ("c. 1828")      'a' after ("aft. 1880")      'b' before
"""
import datetime
import json
import os
import re
import subprocess
import sys
import unicodedata

MONTHS = {m: i + 1 for i, m in enumerate(
    ['jan', 'feb', 'mar', 'apr', 'may', 'jun', 'jul', 'aug', 'sep', 'oct', 'nov', 'dec'])}
BRANCHES = ('mustermann', 'lefaux', 'vandersample', 'tresample')
LIVING_WINDOW = 110


def parse_date(text):
    t = (text or '').strip()
    if not t:
        return None
    low = t.lower()
    q = ''
    m = re.match(r'^(c\.|ca\.|circa|abt\.?|about|aft\.?|after|bef\.?|before)\s*', low)
    if m:
        word = m.group(1)
        q = 'a' if word.startswith('af') else 'b' if word.startswith('be') else 'c'
        low = low[m.end():]
    m = re.match(r'^(?:(\d{1,2})\s+)?(?:([a-z]{3})[a-z]*\.?\s+)?(\d{4})$', low)
    if not m:
        return {'raw': t, 'bad': True}
    day, mon, year = m.groups()
    out = {'y': int(year), 'q': q, 't': t}
    if mon:
        if mon not in MONTHS:
            return {'raw': t, 'bad': True}
        out['m'] = MONTHS[mon]
        if day:
            out['d'] = int(day)
    elif day:
        return {'raw': t, 'bad': True}
    return out


# ---- Star signs -------------------------------------------------------------------------------------------
# Sun sign and Moon sign for everyone with a full birth date, worked out from where the Sun and Moon really
# were (tropical zodiac), not from a table of dates. No birth times are recorded, so:
#   * a sign is given as certain only if it holds for the whole of that day wherever the person was born;
#     otherwise both possible signs are kept (the Moon changes sign about every two and a half days);
#   * a rising sign cannot be worked out at all (it changes every two hours) and is never guessed.
# England and its American colonies used the old (Julian) calendar until September 1752, so earlier dates
# there are read as old-style dates; such people get os = 1. A date marked "about" gets no signs.
import math
OLD_STYLE_UNTIL = {'England': (1752, 9, 14), 'United States': (1752, 9, 14), 'Ireland': (1752, 9, 14), 'Canada': (1752, 9, 14)}
NORTH_AMERICA = ('United States', 'Canada')


def julian_day(y, m, d, old_style):
    if m <= 2:
        y, m = y - 1, m + 12
    b = 0 if old_style else 2 - y // 100 + y // 400
    return math.floor(365.25 * (y + 4716)) + math.floor(30.6001 * (m + 1)) + d + b - 1524.5


def sun_longitude(jd):
    t = (jd - 2451545.0) / 36525.0
    l0 = 280.46646 + 36000.76983 * t + 0.0003032 * t * t
    m = math.radians(357.52911 + 35999.05029 * t - 0.0001537 * t * t)
    c = ((1.914602 - 0.004817 * t - 0.000014 * t * t) * math.sin(m) + (0.019993 - 0.000101 * t) * math.sin(2 * m)
         + 0.000289 * math.sin(3 * m))
    return (l0 + c) % 360


def moon_longitude(jd):
    t = (jd - 2451545.0) / 36525.0
    lp = 218.3164477 + 481267.88123421 * t
    d = math.radians(297.8501921 + 445267.1114034 * t)
    m = math.radians(357.5291092 + 35999.0502909 * t)
    mp = math.radians(134.9633964 + 477198.8675055 * t)
    f = math.radians(93.2720950 + 483202.0175233 * t)
    terms = ((6.288774, mp), (1.274027, 2 * d - mp), (0.658314, 2 * d), (0.213618, 2 * mp), (-0.185116, m),
             (-0.114332, 2 * f), (0.058793, 2 * d - 2 * mp), (0.057066, 2 * d - m - mp), (0.053322, 2 * d + mp),
             (0.045758, 2 * d - m), (-0.040923, m - mp), (-0.034720, d), (-0.030383, m + mp),
             (0.015327, 2 * d - 2 * f), (-0.012528, mp + 2 * f), (0.010980, mp - 2 * f), (0.010675, 4 * d - mp),
             (0.010034, 3 * mp), (0.008548, 4 * d - 2 * mp), (-0.007888, 2 * d + m - mp), (-0.006766, 2 * d + m),
             (-0.005163, d - mp), (0.004987, d + m), (0.004036, 2 * d - m + mp))
    return (lp + sum(a * math.sin(x) for a, x in terms)) % 360


def star_signs(b, country):
    """[sun, moon, old_style]; each sign is 0-11 (Aries first) or a pair when the day could be either."""
    if not b or b.get('q') or 'm' not in b or 'd' not in b:
        return None
    lim = OLD_STYLE_UNTIL.get(country)
    old = bool(lim and (b['y'], b['m'], b['d']) < lim) or b['y'] < 1582
    jd = julian_day(b['y'], b['m'], b['d'], old)
    # the hours of Universal Time that this calendar day could cover, anywhere the family lived on that side of the ocean
    lo, hi = (4.5, 32.5) if country in NORTH_AMERICA else (-3.5, 24.5)
    out = []
    for fn in (sun_longitude, moon_longitude):
        a, z = int(fn(jd + lo / 24) // 30), int(fn(jd + hi / 24) // 30)
        out.append(a if a == z else [a, z])
    return out + [1 if old else 0]


def load_ancestors(path):
    s = open(path, encoding='utf8').read()
    m = re.search(r'const\s+ANCESTORS\s*=\s*', s)
    if not m:
        sys.exit('ANCESTORS not found in ' + path)
    data, _ = json.JSONDecoder().raw_decode(s[m.end():])
    return data


RANK = {'': 0, 'proven': 0, 'probable': 1, 'working theory': 2, 'educated guess': 2}
RANK_WORD = ['', 'probable', 'unproven']


def chain_ratings(anc):
    """Weakest link between each person and the centre, best path per person ID."""
    by_ahn = {int(a['ahn']): a for a in anc.values()}
    best = {}
    for ahn, a in by_ahn.items():
        worst, n = 0, ahn // 2
        while n >= 1:
            child = by_ahn.get(n)
            if child is None:
                worst = 2
                break
            key = (child.get('uncertainty') or '').strip().lower()
            if key not in RANK:
                sys.exit('Unknown rating "%s" on %s' % (child.get('uncertainty'), child.get('pid')))
            worst = max(worst, RANK[key])
            n //= 2
        pid = a.get('pid') or ''
        best[pid] = min(best.get(pid, 9), worst)
    return best


# ---- Crossings -------------------------------------------------------------

# Ports for a move, by the StoryMap's CROSSINGS entry for that line.
#   'doc'      the record names this move's own port(s); the StoryMap's note is shown.
#   'probable' no record for this move itself; the owner allows strong theories,
#              shown fainter and labelled. The sentence is ours, so keep it to
#              what the StoryMap note supports.
PORTS_FOR_MOVE = {
    'M01': ('mustermann|Mustermann|1', 'doc', ''),
    'M04': ('mustermann|Weber|3', 'doc', ''),
    'M07': ('mustermann|Brandt|4', 'doc', ''),
    'M09': ('mustermann|Schulte|4', 'doc', ''),
    'M10': ('lefaux|Lefaux|11', 'doc', ''),
    'M13': ('lefaux|Schaeffer|11', 'doc', ''),
    'M14': ('lefaux|Rousseau|11', 'doc', ''),
    'M15': ('lefaux|Thill|13', 'doc', ''),
    'M16': ('vandersample|Vandersample|16', 'doc', ''),
    'M19': ('vandersample|Vandersample|19', 'doc', ''),
    'M20': ('vandersample|Desmet|19', 'doc', ''),
    'M21': ('tresample|Tresample|22', 'doc', ''),
    'M24': ('tresample|Penrose|22', 'doc', ''),
    'M25': ('tresample|Gerlach|24', 'doc', ''),
}


# The ship drawn for each crossing, and the line about it in the story.
#   kind: which drawing (see the symbols in discoveries.html)
#   named: True when a record names the ship; otherwise the line is an educated guess
#          (the owner allows these) and must read as one: "probably", "perhaps".
SHIPS = {
    'M01': ('bark', False, 'Probably a bark: ten weeks under sail from Bremen to Galveston.'),
    'M04': ('bark', False, 'Probably a bark, like most ships in the Bremen to Texas trade of the 1840s.'),
    'M07': ('sail', False, 'Probably still a sailing ship: steam was only beginning to take the Bremen trade.'),
    'M09': ('steam', False, 'Probably a Hamburg line steamer: thirteen days to New York.'),
    'M10': ('sail', False, 'Probably a cotton ship under sail, going back to New Orleans for the next load.'),
    'M13': ('sail', False, 'Probably a cotton ship under sail, going back to New Orleans for the next load.'),
    'M14': ('sail', False, 'Probably a wine ship under sail, from Bordeaux to New Orleans.'),
    'M15': ('steam2', False, "Probably one of the Holland America Line's steamers out of Rotterdam."),
    'M16': ('liner', False, 'The Flandria Star, Antwerp to New York (passenger list).'),
    'M19': ('liner1', False, 'Probably a Red Star Line liner, Antwerp to New York.'),
    'M20': ('liner1', False, 'Probably a Red Star Line liner, Antwerp to New York.'),
    'M21': ('steam', False, 'Probably an American Line steamer, Liverpool to Philadelphia.'),
    'M24': ('steam2', False, 'Probably a mail steamer out of Liverpool.'),
    'M25': ('steam', False, 'Probably a North German Lloyd steamer, Bremen to Baltimore.'),
}


def era_ship(year):
    return '1600' if year < 1700 else 'sail' if year < 1870 else 'steam' if year < 1885 else 'steam2' if year < 1900 else 'liner'


def js_literal(src, name):
    """Read a JavaScript object or array literal from a page, by way of node."""
    m = re.search(r'(?:const|var|let)\s+' + name + r'\s*=\s*', src)
    if not m:
        sys.exit(name + ' not found in storymap.html')
    i = j = m.end()
    opener = src[i]
    closer = {'[': ']', '{': '}'}[opener]
    depth, quote = 0, None
    while True:
        ch = src[j]
        if quote:
            if ch == '\\':
                j += 1
            elif ch == quote:
                quote = None
        elif ch in '\'"`':
            quote = ch
        elif ch == '/' and src[j + 1] == '/':
            j = src.index('\n', j)
        elif ch == opener:
            depth += 1
        elif ch == closer:
            depth -= 1
            if depth == 0:
                break
        j += 1
    run = subprocess.run(
        ['node', '-e', 'console.log(JSON.stringify(eval("(" + require("fs").readFileSync(0, "utf8") + ")")))'],
        input=src[i:j + 1], capture_output=True, text=True)
    if run.returncode:
        sys.exit('node could not read %s: %s' % (name, run.stderr[:300]))
    return json.loads(run.stdout)


def name_tokens(text):
    t = unicodedata.normalize('NFKD', text or '').encode('ascii', 'ignore').decode().lower()
    return set(w for w in re.findall(r'[a-z]+', t) if len(w) > 2)


def sea_route(eu, am, dep, arr, via, ports, exits, approaches, south=None):
    """The course the StoryMap's seaRouteFor() draws, as [lat, lng] points. dep is a key of the StoryMap's EU_PATHS."""
    pts = [eu]
    northern = not dep and eu[0] > 57.5
    path = exits.get(dep) if dep else None
    if path:
        pts.extend([p[0], p[1]] for p in path['pts'])
        northern = bool(path.get('north'))
    elif northern:
        pts.extend([[59.7, -1.8], [57.8, -12]])
    elif eu[1] < -5.5 and eu[0] > 51:
        pts.append([51.2, -11])
    else:
        pts.append([49.5, -8])
    if south:
        pts.extend([p[0], p[1]] for p in south)
    else:
        pts.append([53.5, -30] if northern else [49.5, -30])
        pts.append([47.8, -45])
    if arr:
        pts.extend(approaches[arr])
        pts.append(ports[arr])
    else:
        pts.append([44.3, -56])
    pts.extend(via or [])
    pts.append(am)
    return pts


def load_crossings(path, anc, people_ids):
    src = open(path, encoding='utf8').read()
    moves = js_literal(src, 'ALL_MIGRATIONS')
    a = src.index('    const PORTS = {')
    b = src.index('    // Round each corner a little', a)
    run = subprocess.run(['node', '-e', 'const block = require("fs").readFileSync(0, "utf8"); console.log(JSON.stringify(eval("(function(){" + block + "; return { cross: CROSSINGS, ports: PORTS, approaches: PORT_APPROACH, eu: EU_PATHS, south: LANE_SOUTH }; })()")))'],
                         input=src[a:b], capture_output=True, text=True)
    if run.returncode:
        sys.exit('node could not read the sea-route tables in storymap.html: ' + run.stderr[:300])
    sea = json.loads(run.stdout)
    cross, ports, approaches, exits = sea['cross'], sea['ports'], sea['approaches'], sea['eu']
    lane_south = sea['south']
    land = json.load(open('tools/discoveries_land.json', encoding='utf8'))

    def xy(p):
        return [round((p[1] - land['lng0']) * land['k'], 1), round(land['lat1'] - p[0], 1)]

    atl = [m for m in moves if m.get('branch') in BRANCHES and m['fLng'] > -30 and m['tLng'] < -30]
    ids = set(m['id'] for m in atl)
    for mid, (key, _, _) in PORTS_FOR_MOVE.items():
        if mid not in ids:
            sys.exit('PORTS_FOR_MOVE names move %s, which is no longer an Atlantic move on the StoryMap' % mid)
        if key not in cross:
            sys.exit('PORTS_FOR_MOVE names crossing %s, which is no longer in the StoryMap' % key)

    # Each Wheel emigrant goes with the one move that names them best, in the same branch and years.
    emig = {}
    for a in anc.values():
        if a.get('pid') in people_ids and a.get('emigrationYear'):
            emig[a['pid']] = a
    pairs, unmatched = {}, []
    for pid, a in sorted(emig.items()):
        given = name_tokens((a.get('given') or '').split()[0] if a.get('given') else '')
        sur = name_tokens(a.get('surname')) | name_tokens(a.get('otherNames'))
        best = None
        for m in atl:
            if m['branch'] != (a.get('branch') or '').lower():
                continue
            if not (m['yL'] - 1 <= a['emigrationYear'] <= m['yA'] + 1):
                continue
            who = name_tokens(m['who'])
            score = (1 if given & who else 0) + (1 if sur & who else 0)
            if not score:
                continue
            rank = (score, -abs(m['yL'] - a['emigrationYear']))
            if best is None or rank > best[0]:
                best = (rank, m['id'], score)
        if best:
            pairs.setdefault(best[1], []).append((pid, a['name'], best[2]))
        else:
            unmatched.append('%s %s (%s)' % (pid, a['name'], a['emigrationYear']))

    out, no_ship = [], []
    for mid in SHIPS:
        if mid not in ids:
            sys.exit('SHIPS names move %s, which is no longer an Atlantic move on the StoryMap' % mid)
    for m in sorted(atl, key=lambda z: (z['yL'], z['yA'], z['id'])):
        c = {'id': m['id'], 'b': m['branch'], 'who': m['who'], 'from': m['from'], 'to': m['to'],
             'yL': m['yL'], 'yA': m['yA'], 'note': m.get('storyNote') or ''}
        if m.get('st') != 'solid':
            c['st'] = (m.get('statusLabel') or 'Probable').capitalize()
        dep = arr = None
        via = None
        south = None
        if m['id'] in PORTS_FOR_MOVE:
            key, kind, sentence = PORTS_FOR_MOVE[m['id']]
            info = cross[key]
            usual = info.get('usual') or {}
            dep = info.get('depPath') or info.get('dep') or usual.get('eu')
            arr, via = info.get('arr') or usual.get('arr'), info.get('via')
            south = lane_south if info.get('lane') == 'south' else None
            c['pk'] = kind
            c['pt'] = sentence or info.get('note', '')
        if abs(m['tLat'] - (ports.get(arr) or [0, 0])[0]) < 0.3 and abs(m['tLng'] - (ports.get(arr) or [0, 0])[1]) < 0.3:
            via = None   # the move ends at the port itself
        line = sea_route([m['fLat'], m['fLng']], [m['tLat'], m['tLng']], dep, arr, via, ports, exits, approaches, south)
        c['path'] = [xy(p) for p in line]
        c['dots'] = [xy(ports[x]) for x in ((info.get('dep') if m['id'] in PORTS_FOR_MOVE else None) or dep, arr) if x and x in ports]
        c['ppl'] = [pid for pid, _, _ in pairs.get(m['id'], [])]
        if m['id'] in SHIPS:
            kind, named, line = SHIPS[m['id']]
            c['ship'] = {'k': kind, 't': line}
            if named:
                c['ship']['n'] = 1
        else:
            c['ship'] = {'k': era_ship(m['yL']), 't': ''}
            no_ship.append('%s %s (%s)' % (m['id'], m['who'], m['yL']))
        out.append(c)
    report = []
    if no_ship:
        report.append('  NEW crossings with no ship line yet (drawn by era; add them to SHIPS): ' + '; '.join(no_ship))
    for m in sorted(atl, key=lambda z: z['yL']):
        for pid, name, score in pairs.get(m['id'], []):
            report.append('  %s %s  ->  %s %s (%s)%s' % (pid, name, m['id'], m['who'], m['yL'],
                                                     '' if score == 2 else '   [one name only]'))
    return out, {'w': land['w'], 'h': land['h'], 'd': land['d'], 'lng0': land['lng0'], 'lat1': land['lat1'], 'k': land['k']}, report, unmatched


# DRAFT topics for "Sort the shelf: By topic" on the Bookshelf. One topic per story, by story title.
# These are the Discoveries chat's first guess (2 Dec 2026), not yet approved by the owner. The right home for them
# is a "Topic" column on the Family Lore tab of the Master Sheet, carried through the StoryMap like everything else;
# when that column exists, read it from the StoryMap and delete this table. A story not listed gets "Not sorted yet".
STORY_TOPICS = {
    'On the move': [
        'The town the sea took',
        'Four children and one oxcart',
        'Eight days up the river',
        'The round trip that took seven years',
        'Remi went first',
    ],
    'Weddings': [
        'A letter, a ticket and a proposal',
        'Strangers at Le Havre, engaged in New Orleans',
        'The switchboard and the machinist',
    ],
    'Home and land': [
        'Apples instead of cotton',
        'The night the oranges froze',
        'A pasty in every lunch pail',
    ],
    'Children': [
        'Born on the Fourth of July',
        'Named for the month',
        'Two presents or none',
        'Twenty minutes apart',
    ],
    'War and soldiers': [
        'A medic and a nurse',
        'Marcel in France',
        'A week before the Armistice',
    ],
    'Goodbyes': [
        'The sister who stayed',
        'The cholera summer',
    ],
    'In the records': [
        'A hundred and one candles',
    ],
}


TOPIC_OF = {t: k for k, v in STORY_TOPICS.items() for t in v}

# "Surprise me" on the Bookshelf draws only from these, the most surprising or moving stories (draft picks by the
# Discoveries chat, 3 Dec 2026, for the owner to edit). Picked for drama, oddity, humour, mystery or a turn of fate,
# and mostly ones with a picture. Each becomes st: 1 on its story. If a branch has fewer than 3, Surprise me uses all of it.
STORY_STARS = ['The town the sea took', 'A letter, a ticket and a proposal', 'A medic and a nurse', 'Strangers at Le Havre, engaged in New Orleans', 'The sister who stayed', 'A hundred and one candles', 'The round trip that took seven years', 'Two presents or none', 'Remi went first', 'Twenty minutes apart', 'The night the oranges froze', 'The switchboard and the machinist']


# A fun fact drawn from a family story: (number, the words after it, word above the number, is it a year).
# Each one says only what the story itself says. The page adds a link to the book.
STORY_FACTS = {
    'The town the sea took': (13, 'years: how long Katharina Weber outlived Indianola, the Texas town she landed in. The sea took the town.', '', False),
    'Four children and one oxcart': (7, "was Johann Georg Mustermann's age when he held the oxcart reins on the way to Fredericksburg.", '', False),
    'A letter, a ticket and a proposal': (1, 'letter, one steamship ticket and one question brought Lina Schulte across the ocean to marry August Brandt.', '', False),
    'Apples instead of cotton': (3, 'generations were fed by the Oregon apple orchard Otto and Clara Mustermann planted in 1911.', '', False),
    'Born on the Fourth of July': (1919, 'is when a Mustermann baby arrived during the Independence Day parade, and claimed the fireworks for life.', '', True),
    'Strangers at Le Havre, engaged in New Orleans': (7, 'weeks at sea took Joseph Lefaux and Odile Schaeffer from strangers to engaged.', '', False),
    'The sister who stayed': (44, 'years of monthly letters between Louis Lefaux in St. Louis and his sister Célestine in New Orleans.', '', False),
    'Eight days up the river': (8, 'days up the Mississippi by sternwheeler, with a canary named Monsieur singing the whole way.', '', False),
    'A hundred and one candles': (101, 'candles for Catherine Weydert in 1966, and she said that was about right.', '', False),
    'Marcel in France': (70, 'years after his grandfather left Normandy, Marcel Lefaux sent home a postcard of it from the war.', 'about', False),
    'The round trip that took seven years': (6, 'weeks was the plan when Charles Vandersample went home in 1913. The war kept him in Flanders for five years.', '', False),
    'Two presents or none': (2, 'presents or none: Isabella Maes was baptised on Christmas Day 1795, and never once accepted none.', '', False),
    'Remi went first': (1906, 'is when Remi Vandersample crossed first, and wrote home about the plow works and the bowling lane.', '', True),
    'Twenty minutes apart': (20, 'minutes apart: Thomas and John Tresample, born in March 1890, and nobody outside the family could tell them apart.', '', False),
    'The night the oranges froze': (1, "February night of the Great Freeze split every tree in Franz Gerlach's Florida orange grove.", '', False),
    'A pasty in every lunch pail': (16, "was William Tresample's age when he left Cornwall with his father's mining skills and his mother's pasty recipe.", '', False),
    'The switchboard and the machinist': (3, "calls to the switchboard, and Rose Tresample knew Hank Vandersample's voice.", '', False),
    'A medic and a nurse': (1, 'patient who would not take his medicine brought an Army medic and an Army nurse together.', '', False),
    'Named for the month': (3, 'June: the day June Lefaux was born, and the month she was named for.', '', False),
}


def load_stories(path):
    s = open(path, encoding='utf8').read()
    m = re.search(r'const\s+FAMILY_LORE\s*=\s*', s)
    if not m:
        sys.exit('FAMILY_LORE not found in ' + path)
    data, _ = json.JSONDecoder().raw_decode(s[m.end():])
    md = re.search(r'const\s+DOCS\s*=\s*', s)
    docs, _ = json.JSONDecoder().raw_decode(s[md.end():]) if md else ([], 0)
    by_file = dict((d.get('f'), d) for d in docs if not d.get('x'))
    out, missing = [], []
    for x in data:
        if x.get('b') not in BRANCHES:
            continue
        st = {'y': x.get('year'), 't': x.get('title') or '', 'pl': x.get('mp') or x.get('place') or '',
              'b': x['b'], 'd': x.get('desc') or ''}
        if x.get('who'):
            st['who'] = [w for w in x['who'] if w]
        pics = [f for f in [x.get('f')] + [(m_.get('f') if isinstance(m_, dict) else m_) for m_ in (x.get('more') or [])] if f]
        for f in pics:
            if not os.path.exists(f):
                missing.append('%s: picture %s is not in the repo, left off' % (st['t'], f))
        pics = [f for f in pics if os.path.exists(f)]
        if pics:
            # What the site's document viewer shows for each picture: title, kind and date,
            # caption, source line, transcript and the people in it (all from the StoryMap's DOCS).
            st['f'] = []
            for f in pics:
                d = by_file.get(f) or {}
                pic = {'f': f, 't': d.get('t') or st['t'], 'k': d.get('k') or '',
                       'kd': d.get('kd') if d.get('kd') is not None else (d.get('y') or ''), 'c': d.get('c') or ''}
                src = d.get('sx') if d.get('sx') is not None else ('Source: ' + d['s'] if d.get('s') else '')
                if src:
                    pic['sx'] = src
                if d.get('tx'):
                    pic['tx'] = d['tx']
                if d.get('pp'):
                    pic['pp'] = d['pp']
                if d.get('sh'):
                    pic['sh'] = 1
                if f not in by_file:
                    missing.append('%s: picture %s has no entry in the StoryMap documents, shown without caption or source' % (st['t'], f))
                st['f'].append(pic)
        out.append(st)
    out.sort(key=lambda z: (z['y'] or 0, z['t']))
    titles = set(z['t'] for z in out)
    for t in STORY_FACTS:
        if t not in titles:
            missing.append('STORY_FACTS names "%s", which is no longer a story on the StoryMap; its fact is left out' % t)
    for t in TOPIC_OF:
        if t not in titles:
            missing.append('STORY_TOPICS names "%s", which is no longer a story on the StoryMap' % t)
    for t in STORY_STARS:
        if t not in titles:
            missing.append('STORY_STARS names "%s", which is no longer a story on the StoryMap' % t)
    for z in out:
        z['tp'] = TOPIC_OF.get(z['t'], 'Not sorted yet')
        if z['t'] in STORY_STARS:
            z['st'] = 1
        if z['t'] in STORY_FACTS:
            n, words, pre, year = STORY_FACTS[z['t']]
            z['fact'] = {'n': n, 't': words}
            if pre:
                z['fact']['pre'] = pre
            if year:
                z['fact']['year'] = 1
    return out, missing


# ---- Countries: educated guesses for people the Wheel has no country for -----

EUROPE_WORDS = [('Germany', ['Germany', 'Hesse', 'Oldenburg', 'Westphalia']), ('France', ['France', 'Normandy', 'Alsace', 'Gironde']),
                ('Belgium', ['Belgium', 'Flanders']), ('England', ['England', 'Cornwall']), ('Luxembourg', ['Luxembourg'])]


def guess_countries(anc):
    """Give a country to people the Wheel leaves as Unknown, from their own family, and say why.

    The owner allows educated guesses when they are labelled. Rules, applied over and over until nothing changes:
      1. they died in a place in Europe, so they lived there;
      2. their husband or wife and their child have the same country;
      3. their child's country is in Europe (the child was born there, so the parent lived there);
      4. both their parents have the same country.
    A child in the United States proves nothing about an immigrant parent, so that alone is never used.
    Returns {person ID: (country, reason)}.
    """
    by = dict((int(a['ahn']), a) for a in anc.values())
    known = {}
    for n, a in by.items():
        c = a.get('country') or ''
        if c and c != 'Unknown':
            known[n] = c
    guess = {}
    europe = set(k for k, _ in EUROPE_WORDS) | {'Czech Republic/Bohemia/Moravia', 'Russia/Volga'}
    changed = True
    while changed:
        changed = False
        for n, a in sorted(by.items()):
            if n in known or a.get('private'):
                continue
            c = lambda m: known.get(m)
            spouse, child, pa, ma = (n + 1 if n % 2 == 0 else n - 1), n // 2, 2 * n, 2 * n + 1
            got = None
            death = a.get('deathPlace') or ''
            for country, words in EUROPE_WORDS:
                if any(w in death for w in words):
                    got = (country, 'died there')
                    break
            if not got and c(spouse) and c(spouse) == c(child):
                got = (c(child), 'the same as their husband or wife and their child')
            if not got and c(child) in europe:
                got = (c(child), 'their child was born there')
            if not got and c(pa) and c(pa) == c(ma):
                got = (c(pa), 'the same as both parents')
            if got:
                known[n] = got[0]
                guess[a.get('pid')] = got
                changed = True
    return guess


# ---- Miles travelled -------------------------------------------------------------------------------------
# Every move the StoryMap draws, with its distance as the crow flies (great circle, miles). The sea route was
# longer, so the chart says "at least". [branch, year left, miles, from, to, who, dashed]
def load_moves(path):
    src = open(path, encoding='utf8').read()
    out = []
    for m in js_literal(src, 'ALL_MIGRATIONS'):
        if m.get('branch') not in BRANCHES or not m.get('yL'):
            continue
        la1, lo1, la2, lo2 = map(math.radians, (m['fLat'], m['fLng'], m['tLat'], m['tLng']))
        h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
        mi = round(2 * 3958.8 * math.asin(math.sqrt(h)))
        out.append([m['branch'], int(m['yL']), mi, m.get('from') or '', m.get('to') or '', m.get('who') or '', 1 if m.get('st') == 'dashed' else 0])
    out.sort(key=lambda r: r[1])
    return out


# ---- Subway map --------------------------------------------------------------------------------------------
# Each family line on the StoryMap (its ROUTES) is a subway line through its towns (ALL_ERAS), oldest first.
# Lines join where a wedding joined the families (JOINS, hand-kept: line, line it joins, the station on that line,
# the year, and the words shown). The branch lines meet at the end and run to one last stop, "The next generation":
# no living person is named (owner's privacy rule). Lane order top to bottom is SUBWAY_ORDER; the trunk of each
# branch sits next to the branch it meets.
SUBWAY_ORDER = ['mustermann|Mustermann', 'mustermann|Weber', 'mustermann|Brandt', 'mustermann|Schulte', 'lefaux|Lefaux', 'lefaux|Schaeffer', 'lefaux|Rousseau', 'lefaux|Thill', 'vandersample|Vandersample', 'vandersample|Desmet', 'tresample|Tresample', 'tresample|Penrose', 'tresample|Gerlach']


SUBWAY_TRUNK = {'mustermann': 'mustermann|Mustermann', 'lefaux': 'lefaux|Lefaux', 'vandersample': 'vandersample|Vandersample', 'tresample': 'tresample|Tresample'}


SUBWAY_MEET = [['mustermann', 'lefaux'], ['vandersample', 'tresample']]


JOINS = [
    # (line, joins this line, at its station (ALL_ERAS index), year or None, words)
    ('mustermann|Weber', 'mustermann|Mustermann', 1, 1875, 'Heinrich Mustermann marries Emma Weber'),
    ('mustermann|Schulte', 'mustermann|Brandt', 4, 1882, 'August Brandt marries Lina Schulte'),
    ('mustermann|Brandt', 'mustermann|Mustermann', 6, 1910, 'Otto Mustermann marries Clara Brandt'),
    ('lefaux|Schaeffer', 'lefaux|Lefaux', 11, 1852, 'Joseph Lefaux marries Odile Schaeffer'),
    ('lefaux|Rousseau', 'lefaux|Lefaux', 11, 1884, 'Louis Lefaux marries Amélie Rousseau'),
    ('lefaux|Thill', 'lefaux|Lefaux', 13, 1919, 'Marcel Lefaux marries Margaret Thill'),
    ('vandersample|Desmet', 'vandersample|Vandersample', 19, 1919, 'Charles Vandersample marries Elodie Desmet'),
    ('tresample|Penrose', 'tresample|Tresample', 22, 1887, 'William Tresample marries Jane Penrose'),
    ('tresample|Gerlach', 'tresample|Tresample', 25, 1915, 'Thomas Tresample marries Anna Gerlach'),
]


def short_place(loc):
    t = re.split(r'[,;(]', loc)[0].strip()
    t = re.sub(r'^(Town|City) of ', '', t)
    return re.split(r' & | and ', t)[0].strip()


def load_subway(path):
    src = open(path, encoding='utf8').read()
    m = re.search(r'const\s+ROUTES\s*=\s*', src)
    routes, _ = json.JSONDecoder().raw_decode(src[m.end():])
    eras = js_literal(src, 'ALL_ERAS')
    labels = dict(re.findall(r"\{ key: '(\w+)', label: '([^']+)' \}", src))
    lines, used = [], set()
    for k in SUBWAY_ORDER:
        if k not in routes:
            sys.exit('Subway: route %s is not on the StoryMap any more; update SUBWAY_ORDER' % k)
        stops = sorted(((x['g'], x['y']) for x in routes[k]), key=lambda t: (t[1], t[0]))
        seen, clean = set(), []
        for g, y in stops:
            if g not in seen:
                seen.add(g); clean.append([g, y]); used.add(g)
        b, key = k.split('|')
        lines.append({'k': k, 'b': b, 'lab': labels.get(key, key), 'trunk': SUBWAY_TRUNK[b] == k, 'stops': clean})
    for r in sorted(set(routes) - set(SUBWAY_ORDER)):
        sys.exit('Subway: new StoryMap route %s; add it to SUBWAY_ORDER' % r)
    joins = []
    for f, t, g, y, words in JOINS:
        if not any(st[0] == g for ln in lines if ln['k'] == t for st in ln['stops']):
            sys.exit('Subway: join %s -> %s names station %s, which is not on %s' % (f, t, g, t))
        joins.append({'f': f, 't': t, 'g': g, 'y': y, 'w': words})
    st = {}
    for g in sorted(used):
        e = eras[g]
        st[g] = [short_place(e.get('loc') or ''), e.get('loc') or '', e.get('s'), e.get('e'), e.get('lines') or '', e.get('anc') or '']
    return {'st': st, 'ln': lines, 'jn': joins, 'meet': SUBWAY_MEET}


# ---- At your age ---------------------------------------------------------------------------------------
# What each ancestor did at what age, for the "At your age" chart: marriages, children in our line, crossings,
# citizenship, war service, land, milestones from the Calendar, and the family stories they are in.
# Births, baptisms, deaths and burials are left out on purpose (the owner wants the playful pages light on death).
# Each event: [age, kind, year, text, ref, about]. ref is a person ID (spouse or child) or a story index;
# about = 1 when the birth year is only an estimate. A spouse or child who is not on the public Wheel is not named.
CAL_KIND = {'Marriage': 'wed', 'Naturalization': 'citizen', 'Declaration of intention': 'citizen', 'Emigration': 'sea',
            'Immigration': 'sea', 'Military': 'war', 'Land': 'land', 'Milestone': 'mile'}


def life_events(people, anc, stories, cal_path='calendar-data.js'):
    byid = {p['id']: p for p in people}
    ev = {}

    def age_at(p, y, m=None, d=None):
        b = p.get('b')
        if not b or not y:
            return None
        a = y - b['y']
        if m and b.get('m') and (m, d or 1) < (b['m'], b.get('d') or 1):
            a -= 1
        return a if 0 <= a <= 110 else None

    def add(pid, y, kind, text, ref='', m=None, d=None):
        p = byid.get(pid)
        a = p and age_at(p, y, m, d)
        if a is None or (p.get('d') and y > p['d']['y']):   # a story told after their death is not something they did
            return
        lst = ev.setdefault(pid, [])
        if any(e[1] == kind and abs(e[2] - y) <= 1 for e in lst):
            return
        lst.append([a, kind, y, text, ref, 1 if p['b'].get('q') else 0])

    if os.path.exists(cal_path):
        src = open(cal_path, encoding='utf8').read()
        cal = json.loads(src[src.index('=') + 1:src.rindex(';')])
        for e in cal:
            kind = CAL_KIND.get(e.get('e'))
            if not kind:
                continue
            ids = [x[1] for x in e.get('p') or [] if len(x) > 1 and x[1]]
            for pid in ids:
                if kind == 'wed':
                    other = [x for x in ids if x != pid and x in byid]
                    add(pid, e['y'], 'wed', 'married ' + byid[other[0]]['n'] if other else 'married', other[0] if other else '', e.get('m'), e.get('d'))
                elif e.get('t'):
                    add(pid, e['y'], kind, e['t'].rstrip('.'), '', e.get('m'), e.get('d'))
    for p in people:
        if p.get('em'):
            add(p['id'], p['em'], 'sea', 'crossed the ocean')
    by_ahn = {int(a['ahn']): a for a in anc.values()}
    for n, a in by_ahn.items():
        child = by_ahn.get(n // 2) if n > 1 else None
        cp = child and byid.get(child.get('pid') or '')
        if cp and cp.get('b'):
            add(a.get('pid') or '', cp['b']['y'], 'child', 'had ' + cp['n'], cp['id'], cp['b'].get('m'), cp['b'].get('d'))
    for k, st in enumerate(stories):
        for pid in st.get('who') or []:
            if st.get('y'):
                add(pid, int(st['y']), 'story', st['t'], k)
    n = 0
    for pid, lst in ev.items():
        lst.sort()
        byid[pid]['ev'] = lst
        n += len(lst)
    return n


def main():
    dry = '--dry-run' in sys.argv
    this_year = datetime.date.today().year
    people, seen, skipped_living, bad_dates, private, guessed, still = [], set(), [], [], 0, [], []
    anc = load_ancestors('wheel.html')
    chain = chain_ratings(anc)
    cguess = guess_countries(anc)
    for a in anc.values():
        if a.get('private'):
            private += 1
            continue
        pid = a.get('pid') or ''
        if not pid or pid in seen:
            continue
        seen.add(pid)
        b, d = parse_date(a.get('birthDate')), parse_date(a.get('deathDate'))
        for label, v in (('birth', b), ('death', d)):
            if v and v.get('bad'):
                bad_dates.append('%s %s: %s date "%s" not understood, left blank' % (pid, a['name'], label, v['raw']))
        b = None if (b and b.get('bad')) else b
        d = None if (d and d.get('bad')) else d
        maybe_living = d is None and (
            (b is not None and b['y'] > this_year - LIVING_WINDOW) or (b is None and a.get('gen', 99) <= 3))
        if maybe_living:
            skipped_living.append('%s %s' % (pid, a['name']))
            continue
        branch = (a.get('branch') or '').lower()
        if branch not in BRANCHES:
            continue
        given = re.sub(r'["“”(][^"“”)]*["“”)]', ' ', a.get('given') or '').split()
        country = a.get('country') or ''
        p = {'id': pid, 'n': a['name'], 'f': given[0] if given else '', 's': a.get('sex') or '',
             'br': branch, 'g': a.get('gen'), 'c': '' if country == 'Unknown' else country,
             'u': RANK_WORD[chain[pid]]}
        if not p['c'] and pid in cguess:
            p['c'] = cguess[pid][0]
            p['cg'] = 1
            guessed.append('%s %s: %s (%s)' % (pid, a['name'], cguess[pid][0], cguess[pid][1]))
        elif not p['c']:
            still.append('%s %s' % (pid, a['name']))
        if b:
            p['b'] = b
            z = star_signs(b, p['c'])
            if z:
                p['z'] = z[:2]
                if z[2]:
                    p['os'] = 1
        if d:
            p['d'] = d
        if a.get('emigrationYear'):
            p['em'] = int(a['emigrationYear'])
        # Military: the war, and whether the record shows service (1) or only a draft card (0).
        # Entries that are only a note to go and look ("to check", "Possible") are left out.
        mil = []
        for m_ in a.get('military') or []:
            unit = (m_.get('unit') or '')
            if re.search(r'to check|Possible', unit):
                continue
            mil.append([m_.get('conflict') or '', 0 if re.search(r'Draft registration', unit) else 1])
        if mil:
            p['mil'] = mil
        people.append(p)

    people.sort(key=lambda p: p['id'])
    print('People written: %d (private on the Wheel and left out: %d)' % (len(people), private))
    print('Left out as possibly living: %s' % (', '.join(skipped_living) or 'nobody'))
    for line in bad_dates:
        print('  ' + line)
    print('With a birth year: %d; with a death year: %d; with both: %d' % (
        sum(1 for p in people if 'b' in p), sum(1 for p in people if 'd' in p),
        sum(1 for p in people if 'b' in p and 'd' in p)))
    zs = [p for p in people if 'z' in p]
    print('Star signs: %d people with a full birth date; Sun sign certain for %d, Moon sign certain for %d; read as old-style dates: %d' % (
        len(zs), sum(1 for p in zs if isinstance(p['z'][0], int)), sum(1 for p in zs if isinstance(p['z'][1], int)),
        sum(1 for p in zs if p.get('os'))))
    print('Place in the tree: proven %d, probable %d, unproven %d' % tuple(
        sum(1 for p in people if p['u'] == w) for w in RANK_WORD))
    print('Countries guessed from the family: %d' % len(guessed))
    for line in guessed:
        print('  ' + line)
    print('Still no country: %d: %s' % (len(still), '; '.join(still)))
    stories, missing = load_stories('storymap.html')
    print('Family stories written: %d (%d with a picture)' % (len(stories), sum(1 for z in stories if 'f' in z)))
    for line in missing:
        print('  ' + line)
    print('At your age: %d dated life events for %d ancestors' % (life_events(people, anc, stories), sum(1 for p in people if p.get('ev'))))
    subway = load_subway('storymap.html')
    print('Subway map: %d lines, %d stations, %d joins' % (len(subway['ln']), len(subway['st']), len(subway['jn'])))
    moves = load_moves('storymap.html')
    print('Moves for Miles travelled: %d, %d miles in all' % (len(moves), sum(r[2] for r in moves)))
    crossings, land, report, unmatched = load_crossings('storymap.html', anc, set(p['id'] for p in people))
    print('Atlantic crossings written: %d (%d with ports from a record, %d from a theory)' % (
        len(crossings), sum(1 for c in crossings if c.get('pk') == 'doc'),
        sum(1 for c in crossings if c.get('pk') in ('probable', 'perhaps'))))
    print('Wheel emigrants placed on a crossing, by name and year:')
    for line in report:
        print(line)
    print('Wheel emigrants not placed on any crossing: %s' % (', '.join(unmatched) or 'none'))
    if dry:
        print('Dry run: nothing written.')
        return
    # Dates the way people say them (date rules, D1 = A, 5 Dec 2026): full month names, full-year spans.
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from full_month_names import fix as _fm
    _full = lambda o: json.loads(_fm(json.dumps(o, ensure_ascii=False))[0])
    people, crossings, stories, moves, subway = (_full(people), _full(crossings), _full(stories),
                                                 _full(moves), _full(subway))
    body = json.dumps(people, ensure_ascii=False, separators=(',', ':'))
    with open('discoveries-data.js', 'w', encoding='utf8') as f:
        f.write('/* Written by tools/build_discoveries.py from wheel.html. Do not edit by hand. */\n')
        f.write('window.DISCOVERY_PEOPLE=' + body + ';\n')
        f.write('window.DISCOVERY_CROSSINGS=' + json.dumps(crossings, ensure_ascii=False, separators=(',', ':')) + ';\n')
        f.write('window.DISCOVERY_LAND=' + json.dumps(land, separators=(',', ':')) + ';\n')
        # "Back then" history notes for stories (tools/stories/story_context.json, Research Desk-checked; story_people.py)
        _ctx_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'stories', 'story_context.json')
        if os.path.exists(_ctx_path):
            _ctx = json.load(open(_ctx_path, encoding='utf-8')).get('stories', {})
            for _s in stories:
                _c = _ctx.get(_s.get('t'))
                if _c and _c.get('ctx'):
                    _s['ctx'] = _c['ctx']
                    _s['src'] = _c.get('src', [])
        # "Source" notes for stories (tools/stories/story_sources.json; story_sources.py)
        _so_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'stories', 'story_sources.json')
        if os.path.exists(_so_path):
            _so = json.load(open(_so_path, encoding='utf-8')).get('stories', {})
            for _s in stories:
                if _so.get(_s.get('t')):
                    _s['so'] = _so[_s['t']]
        f.write('window.DISCOVERY_STORIES=' + json.dumps(stories, ensure_ascii=False, separators=(',', ':')) + ';\n')
        f.write('window.DISCOVERY_MOVES=' + json.dumps(moves, ensure_ascii=False, separators=(',', ':')) + ';\n')
        f.write('window.DISCOVERY_SUBWAY=' + json.dumps(subway, ensure_ascii=False, separators=(',', ':')) + ';\n')
    print('Wrote discoveries-data.js')
    # The home page shows one fun fact a day. It gets its own small file so it does not have to load everything.
    home = []
    for k, z in enumerate(stories):
        if 'fact' in z:
            home.append({'n': z['fact']['n'], 't': z['fact']['t'], 'pre': z['fact'].get('pre', ''), 'year': z['fact'].get('year', 0),
                         'b': z['b'], 'href': 'discoveries.html?view=stories&book=%d' % k})
    with open('discoveries-home.js', 'w', encoding='utf8') as f:
        f.write('/* Written by tools/build_discoveries.py. Do not edit by hand. */\n')
        f.write('window.FAMILY_FUN_FACTS=' + json.dumps(home, ensure_ascii=False, separators=(',', ':')) + ';\n')
    print('Wrote discoveries-home.js (%d fun facts for the home page)' % len(home))


if __name__ == '__main__':
    main()
