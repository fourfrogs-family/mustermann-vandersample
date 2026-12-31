#!/usr/bin/env python3
"""Family Mysteries: evidence worth solving (Halley, 25 Dec 2026). Same code as Clint's site; the wording per question for this
archive was graded by the Research frog (Discovery lane) on 25 Dec, read back by the Research Desk.

  - "What that suggests (not proof)" becomes "What seems likely" where the records support a guess, with the reason, or
    "What we don't know" where they don't. A record that points the other way is said too ("Against it").
  - The repeated "What we need" label goes; the question to the family stays (FQC-034).
  - A record this site already holds is a link that opens it, not "No copy here yet".
  - Photo questions ask about that photo.
mysteries.html is the page's source here (solve-data.json is kept in step for the wording it holds). Discoveries and the
Wheel read their question from this page.
    python3 tools/mysteries_evidence_25dec.py [--check]
"""
import html, json, os, re, sys
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CHECK = '--check' in sys.argv
L, U = 'What seems likely', "What we don't know"
paper = lambda n: 'discoveries.html?view=papers&paper=%d' % n
rec = lambda f: 'discoveries.html?view=records&photo=images/' + f
A, R, S = 'Read the article', 'See the record', 'Read the story'
# id: head, text, optional against / need (graded for this archive, 25 Dec)
M = {
 'johann-parents': dict(h=L, t="Probably Heinrich and Anna Elisabeth, the names the family tree gives.",
   against=('Still missing', 'No record names his parents.')),
 'jan-parents': dict(h=L, t="Probably Petrus and Isabella. His death record names them, from details a grandson gave.",
   against=('Against it', 'A grandson may not have known. No record from his own lifetime names them.')),
 'which-richard': dict(h=U, t="Two Richards were baptised close together. His age at burial points to one of them, but an age alone can't tell them apart."),
 'anton-parents': dict(h=U, t="Konrad and Katharina are a working theory. No record we have names his parents."),
}
esc = lambda s: html.escape(s, quote=True)
SEE = '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="M21 21l-4.300-4.300M11 8v6M8 11h6"/></svg> '
NONE = '<span class="rec-none">No copy here yet</span>'
def link(h, lab): return '<a class="rec-see" data-me25 href="%s">%s%s</a>' % (esc(h), SEE, lab)
def books():
    s = open('discoveries-data.js', encoding='utf-8').read(); return s
def block(b, id):
    m = M[id]
    def one(o, n, c):
        assert c.count(o) == 1, (id, o[:60], c.count(o)); return c.replace(o, n)
    b = b.replace('<span class="lab">What we need</span>', '')
    if m.get('need'): b = re.sub(r'(<p class="my-need">).*?(</p>)', lambda x: x[1] + esc(m['need']) + x[2], b, count=1)
    if id.startswith('photo-'): b = b.replace(NONE, '')
    if m.get('h'):
        r = re.compile(r'<h3>(?:What that suggests <span class="tag">\(not proof\)</span>|What seems likely|What we don&#x27;t know)</h3><p class="inf">(.*?)</p>(?:<p class="inf inf-alt">.*?</p>)?', re.S)
        if not r.findall(b):   # a question with no guess section yet: "What remains open" becomes it, or it goes under the records
            sec = '<h3>%s</h3><p class="inf">%s</p>' % (esc(m['h']), esc(m['t']))
            if '<h3>What remains open</h3>' in b:
                b = re.sub(r'<h3>What remains open</h3><p>.*?</p>', lambda x: sec, b, count=1, flags=re.S)
            else:
                i = b.index('<h3>What the records say</h3>'); j = b.index('</ul>', b.index('<ul class="src"', i)) + 5
                b = b[:j] + sec + b[j:]
        assert len(r.findall(b)) == 1, id
        t = esc(m['t']) if m.get('t') else r.search(b)[1]
        alt = '<p class="inf inf-alt"><b>%s:</b> %s</p>' % (esc(m['against'][0]), esc(m['against'][1])) if m.get('against') else ''
        b = r.sub(lambda x: '<h3>%s</h3><p class="inf">%s</p>%s' % (esc(m['h']), t, alt), b)
    for k, v in (m.get('rows') or {}).items():
        if not v: continue
        i = b.index('<b>' + esc(k)); j = b.index('</li>', i); seg = b[i:j]
        new = re.sub(r'<span class="rec-none">No copy here yet</span>|<a class="rec-see" data-me25.*?</a>', lambda x: link(*v), seg)
        assert 'data-me25' in new, (id, k); b = b[:i] + new + b[j:]
    for k, v in (m.get('rowtext') or {}).items():
        b = re.sub(r'(<b>' + re.escape(esc(k)) + r'</b>).*?(<span class="rec-(?:see|none)")', lambda x: x[1] + esc(v) + x[2], b, count=1)
    b = re.sub(r'<li data-me25-add>.*?</li>', '', b, flags=re.S)
    add = ''
    for t, x, h, lab in m.get('add') or []:
        if h and h.startswith('STORY:'): h = 'discoveries.html?view=stories&book=%d' % BOOK[h[6:]]
        add += '<li data-me25-add><span class="rec"><span class="rec-tx"><b>%s</b>%s%s</span></span></li>' % (esc(t), esc(x), link(h, lab) if h else NONE)
    if add: i = b.index('<ul class="src">'); j = b.index('</ul>', i); b = b[:j] + add + b[j:]
    if m.get('next'): b = re.sub(r'(<ul class="next">).*?(</ul>)', lambda x: x[1] + ''.join('<li>%s</li>' % esc(n) for n in m['next']) + x[2], b, count=1, flags=re.S)
    return b
BOOK = {}
bk = open('discoveries.html', encoding='utf-8').read()
D = open('discoveries-data.js', encoding='utf-8').read()
mm = re.search(r'STORIES\s*=\s*(\[)|"stories":\s*(\[)', D)
def load_books():
    # the stories array in the order the page numbers them (?book=N)
    dec = json.JSONDecoder()
    for m in re.finditer(r'\[\{"y":', D):
        try: arr, _ = dec.raw_decode(D[m.start():])
        except ValueError: continue
        if len(arr) > 40 and 't' in arr[0]: return {x['t']: i for i, x in enumerate(arr)}
    raise SystemExit('stories not found')
BOOK = load_books() if any(t[2].startswith('STORY:') for m in M.values() for t in m.get('add') or [] if t[2]) else {}
CSS_A, CSS_Z = '/* MYST-EVIDENCE-25DEC */', '/* MYST-EVIDENCE-25DEC-END */'
CSS = CSS_A + ' .my .inf-alt{margin-top:.35em} .my a.rec-see{text-decoration:underline;text-underline-offset:2px;min-height:28px} ' + CSS_Z
s0 = s = open('mysteries.html', encoding='utf-8').read()
n = 0
COUNCIL = json.load(open('tools/mysteries/council_31dec.json', encoding='utf-8'))['q'] if os.path.exists('tools/mysteries/council_31dec.json') else {}
def sub(x):
    global n
    if x[1] in COUNCIL: n += 1; return x[0]   # 31 Dec: worded by tools/mysteries/council_31dec.json
    if x[1] not in M: raise SystemExit('no wording for ' + x[1])
    n += 1; return block(x[0], x[1])
s = re.sub(r'<details class="my" id="([^"]+)".*?</script>', sub, s, flags=re.S)
s = re.sub(re.escape(CSS_A) + '.*?' + re.escape(CSS_Z), '', s, flags=re.S)
i = s.index('</style>'); s = s[:i] + CSS + s[i:]
out = {'mysteries.html': (s0, s)}
d0 = d = bk
d = d.replace("if (m.need) { var lb = document.createElement('b'); lb.textContent = 'What we need'; n.append(lb, document.createTextNode(m.need)); }", "if (m.need) n.textContent = m.need;   /* FQC-034 */")
out['discoveries.html'] = (d0, d)
p0 = p = open('mysteries-page.js', encoding='utf-8').read()
out['mysteries-page.js'] = (p0, p)
bad = 0
for f, (a, b) in out.items():
    if a != b:
        bad = 1
        if not CHECK: open(f, 'w', encoding='utf-8').write(b)
    print(f, 'up to date' if a == b else ('would change' if CHECK else 'updated'))
print(n, 'questions'); sys.exit(CHECK and bad)
