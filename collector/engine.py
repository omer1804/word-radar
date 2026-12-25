"""Turns trending searches into signals. The same rules serve the replay and the live feed."""
import json, math, os, re, unicodedata
def strip(s):
    """Drops accents, then puts Korean and other composed letters back together."""
    return unicodedata.normalize('NFC', ''.join(c for c in unicodedata.normalize('NFKD', s) if not unicodedata.combining(c)))

HERE = os.path.dirname(os.path.abspath(__file__))
CFG = json.load(open(os.path.join(HERE, 'topics.json'), encoding='utf-8'))
EXCLUDE = re.compile(strip(CFG['exclude']))
rx = lambda t, k: re.compile(strip(t[k])) if t.get(k) else None
TOPICS = {t['id']: dict(t, rx=rx(t, 're'), no=rx(t, 'not'), hrx=rx(t, 'head'), srx=rx(t, 'strong')) for t in CFG['topics']}
WHERE = {c: v[1:3] for c, v in json.load(open(os.path.join(HERE, '..', 'site', 'data', 'places.json'), encoding='utf-8'))['c'].items()}
SPORT = re.compile(r'coach|premier league|\bfc\b|\bcup\b|\bnba\b|\bnfl\b|\bmlb\b|\bnhl\b|football|soccer|cricket|\bwicket|midfielder|striker|entrenador|futbol|futebol|fussball|calcio|box office|episode|season \d|כדורגל|כדורסל|מאמן')
H = 3600

def plain(s):
    return strip(s.lower()).replace('ı', 'i').replace('ł', 'l').replace('đ', 'd')

def topic_of(text, heads=()):
    """The topic of a search, from the words typed. A person's name says nothing by itself, so for business the linked headlines count too."""
    p = plain(text); out = EXCLUDE.search(p)
    for k, t in TOPICS.items():
        if (out and not t.get('raw')) or (t['no'] and t['no'].search(p)): continue
        if t['rx'].search(p) or (t['srx'] and t['srx'].search(p)): return k
    H_ = [plain(h) for h in heads]
    if out or not H_ or any(SPORT.search(h) for h in H_): return None
    for k, t in TOPICS.items():
        if t['hrx'] and not (t['no'] and any(t['no'].search(h) for h in [p] + H_)) and sum(bool(t['hrx'].search(h)) for h in H_) * 2 >= len(H_): return k
    return None

DOWN = set('is are down outage outages downdetector detector server servers status not working today now app mail login problem problems issue issues se cayo caido caida de do da del dos hoy fora ar en panne ne fonctionne pas marche aujourd hui storung storungen aktuell heute funktioniert nicht awaria nie dziala dzisiaj coktu mu mi cokme erisim sorunu why my the internet'.split())

def service(w):
    """The name of what is failing, so that two unrelated failures do not become one signal. Empty when no name was typed."""
    return next((x for x in re.findall(r'[^\W\d_]{2,}', plain(w)) if x not in DOWN), '')

SMALL = set('the a an of in on at to for and or is are de la el los las le les du des da do das dos en em no na un una um uma y e et und der die das im am il lo per con a today now live news latest update hoy hoje ahora agora aujourd hui heute nachrichten oggi noticias noticia bugun son dakika berita hari ini 2025 2026 2027 what why how who que por porque como near me'.split())

def subject(k, text):
    """What a search is about once the words of the topic itself are taken out: 'microsoft layoffs' is about microsoft."""
    return set(re.findall(r'[^\W_]{2,}', plain(text))) - SMALL - set(TOPICS[k].get('common', '').split())

def km(a, b):
    if a not in WHERE or b not in WHERE: return 1e9
    (x, y), (u, v) = [(math.radians(p), math.radians(q)) for p, q in (WHERE[a], WHERE[b])]
    return 12742 * math.asin(math.sqrt(math.sin((v - y) / 2) ** 2 + math.cos(y) * math.cos(v) * math.sin((u - x) / 2) ** 2))

def same(k, a, b):
    """Is this one event? Neighbours feel the same tremor; anywhere else the searches must name the same thing."""
    return a['c'] == b['c'] or (TOPICS[k].get('link') == 'near' and km(a['c'], b['c']) < 2500) or bool(subject(k, a['w']) & subject(k, b['w']))

def families(k, A):
    """Splits alerts from the same hours into separate events."""
    out = []
    for a in A:
        hit = [f for f in out if any(same(k, a, b) for b in f)]
        out = [f for f in out if f not in hit] + [sum(hit, []) + [a]]
    out.sort(key=lambda f: -len({a['c'] for a in f}))
    if TOPICS[k].get('absorb') and out and len({a['c'] for a in out[0]}) >= 4: out = [sum(out, [])]      # a quake everyone asks about in their own language
    return [sorted(f, key=lambda a: a['t']) for f in out]

def alerts(rows):
    """rows: {c, t (unix seconds), v, w}. One alert per topic and country until 24 quiet hours pass."""
    out, last = [], {}
    for r in sorted(rows, key=lambda r: r['t']):
        k = r.get('k') or topic_of(r['w'])
        if k not in TOPICS: continue
        t = TOPICS[k]; key = (k, r['c'], service(r['w']) if k == 'down' else '')
        a, s = last.get(key), bool(t['srx'] and t['srx'].search(plain(r['w'])))
        if a and r['t'] - a['end'] <= 24 * H:
            a['end'] = r['t']; a['strong'] |= s
            if r['v'] > a['v']: a['v'], a['w'] = r['v'], r['w']
            a['news'] += r.get('news', [])
        else:
            a = dict(k=k, c=r['c'], t=r['t'], end=r['t'], v=r['v'], w=r['w'], n=r.get('n'), strong=s, news=list(r.get('news', [])))
            last[key] = a; out.append(a)
    return out

def signals(al, usual, live=False):
    """usual: {topic: {country: alerts in the past year}}. No entry for a country means its script is not covered, so 'rare' is unknown.
    live: Google's counts are still growing, so size matters less and countries moving together matters more."""
    out, lots = [], []
    for k, t in TOPICS.items():
        A = sorted((a for a in al if a['k'] == k), key=lambda a: a['t'])
        if k == 'down': lots += [(k, t, [a for a in A if service(a['w']) == n]) for n in sorted({service(a['w']) for a in A})]
        elif A: lots.append((k, t, A))
    for k, t, A in lots:
        for a in A:
            if a['n'] is None: a['n'] = usual.get(k, {}).get(a['c'])
        big, groups, used = t.get('big', 20000) // (4 if live else 1), [], set()
        free = t['type'] == 'move' or k == 'down'                  # the topic itself is the subject
        pack = lambda I: [I] if free else [[next(i for i in I if A[i] is a) for a in f] for f in families(k, [A[i] for i in I])]
        wide = lambda I, n: len({A[i]['c'] for i in I}) >= n
        if t.get('solo'): pass                                    # each country is its own story
        elif t['type'] == 'move' or t.get('chain'):                 # something crossing borders: up to 48 h between stops
            runs = []
            for i, a in enumerate(A):
                if runs and a['t'] - A[runs[-1][-1]]['t'] <= t.get('gap', 48) * H: runs[-1].append(i)
                else: runs.append([i])
            groups = [g for r in runs for g in pack(r) if wide(g, 3)]
        else:                                                     # one event: many countries inside a few hours
            need, win, total = (min(3, t.get('need', 3)) if not t.get('often') else t['need'], 3 * H, 0) if live else (t.get('need', 4), t.get('win', 3) * H, t.get('sum', 10000))
            i = 0
            while i < len(A):
                if i in used or (free and i + 1 < len(A) and A[i + 1]['t'] - A[i]['t'] > H): i += 1; continue
                g = next((f for f in pack([j for j in range(i, len(A)) if j not in used and A[j]['t'] - A[i]['t'] <= win]) if i in f), [])
                if wide(g, need) and sum(A[j]['v'] for j in g) >= total:
                    g = next(f for f in pack([j for j in range(i, len(A)) if j not in used and A[j]['t'] - A[i]['t'] <= 12 * H]) if i in f); groups.append(g); used |= set(g)
                i += 1
        for g in groups: used |= set(g); out.append((k, sorted((A[i] for i in g), key=lambda a: a['t'])))
        for i, a in enumerate(A):
            if i in used: continue
            lim = big if a['n'] is None or a['n'] > 26 or not t.get('often') else big * .4      # what is routine here needs more to stand out
            if a['v'] >= lim or (a['strong'] and a['v'] >= (200 if live else 500)) or (a['n'] is not None and a['n'] <= 2 and a['v'] >= (200 if live else 1000)): out.append((k, [a]))
    return pair(out)

def pair(S):
    """Two countries asking about the very same name become one signal."""
    out = []
    for k, g in S:
        s = subject(k, g[0]['w']) if TOPICS[k].get('common') else None
        o = s and next((o for o in out if o[0] == k and subject(k, o[1][0]['w']) == s and abs(o[1][-1]['t'] - g[0]['t']) <= 48 * H), None)
        if o: o[1].extend(g); o[1].sort(key=lambda a: a['t'])
        else: out.append((k, list(g)))
    return out
