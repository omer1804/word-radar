"""Turns trending searches into signals. The same rules serve the replay and the live feed."""
import json, os, re, unicodedata
def strip(s):
    """Drops accents, then puts Korean and other composed letters back together."""
    return unicodedata.normalize('NFC', ''.join(c for c in unicodedata.normalize('NFKD', s) if not unicodedata.combining(c)))

HERE = os.path.dirname(os.path.abspath(__file__))
CFG = json.load(open(os.path.join(HERE, 'topics.json'), encoding='utf-8'))
EXCLUDE = re.compile(strip(CFG['exclude']))
TOPICS = {t['id']: dict(t, rx=re.compile(strip(t['re']))) for t in CFG['topics']}
H = 3600

def plain(s):
    return strip(s.lower()).replace('ı', 'i').replace('ł', 'l').replace('đ', 'd')

def topic_of(text):
    p = plain(text)
    if EXCLUDE.search(p): return None
    return next((k for k, t in TOPICS.items() if t['rx'].search(p)), None)

DOWN = set('is are down outage outages downdetector detector server servers status not working today now app mail login problem problems issue issues se cayo caido caida de do da del dos hoy fora ar en panne ne fonctionne pas marche aujourd hui storung storungen aktuell heute funktioniert nicht awaria nie dziala dzisiaj coktu mu mi cokme erisim sorunu why my the internet'.split())

def service(w):
    """The name of what is failing, so that two unrelated failures do not become one signal. Empty when no name was typed."""
    return next((x for x in re.findall(r'[^\W\d_]{2,}', plain(w)) if x not in DOWN), '')

def alerts(rows):
    """rows: {c, t (unix seconds), v, w}. One alert per topic and country until 24 quiet hours pass."""
    out, last = [], {}
    for r in sorted(rows, key=lambda r: r['t']):
        k = r.get('k') or topic_of(r['w'])
        if not k: continue
        key = (k, r['c'], service(r['w']) if k == 'down' else '')
        a = last.get(key)
        if a and r['t'] - a['end'] <= 24 * H:
            a['end'] = r['t']
            if r['v'] > a['v']: a['v'], a['w'] = r['v'], r['w']
            a['news'] += r.get('news', [])
        else:
            a = dict(k=k, c=r['c'], t=r['t'], end=r['t'], v=r['v'], w=r['w'], n=r.get('n'), news=list(r.get('news', [])))
            last[key] = a; out.append(a)
    return out

def signals(al, usual, live=False):
    """usual: {topic: {country: alerts in the past year}}. No entry for a country means its script is not covered, so 'rare' is unknown.
    live: Google's counts are still growing, so size matters less and countries moving together matters more."""
    out = []
    lots = []
    for k, t in TOPICS.items():
        A = sorted((a for a in al if a['k'] == k), key=lambda a: a['t'])
        if k == 'down':
            names = {service(a['w']) for a in A}; lots += [(k, t, [a for a in A if service(a['w']) == n]) for n in sorted(names)]
        elif A: lots.append((k, t, A))
    for k, t, A in lots:
        for a in A:
            if a['n'] is None: a['n'] = usual.get(k, {}).get(a['c'])
        big, groups, used = t.get('big', 20000) // (4 if live else 1), [], set()
        if t.get('solo'): pass                                    # breaches in different countries are separate stories
        elif t['type'] == 'move' or t.get('chain'):                 # an idea crossing borders: up to 48 h between stops
            for i, a in enumerate(A):
                if groups and a['t'] - A[groups[-1][-1]]['t'] <= t.get('gap', 48) * H: groups[-1].append(i)
                else: groups.append([i])
            groups = [g for g in groups if len({A[i]['c'] for i in g}) >= 3]
        else:                                                     # one event: many countries inside a few hours
            need, win, total = (3, 3 * H, 0) if live else (t.get('need', 4), t.get('win', 3) * H, t.get('sum', 10000))
            i = 0
            while i < len(A):
                if i + 1 < len(A) and A[i + 1]['t'] - A[i]['t'] > H: i += 1; continue
                g = [j for j in range(i, len(A)) if A[j]['t'] - A[i]['t'] <= win]
                if len({A[j]['c'] for j in g}) >= need and sum(A[j]['v'] for j in g) >= total:
                    g = [j for j in range(i, len(A)) if A[j]['t'] - A[i]['t'] <= 12 * H]; groups.append(g); i = g[-1] + 1
                else: i += 1
        for g in groups: used |= set(g); out.append((k, [A[i] for i in g]))
        for i, a in enumerate(A):
            if i in used: continue
            if a['v'] >= big or (a['n'] is not None and a['n'] <= 2 and a['v'] >= (200 if live else 1000)): out.append((k, [a]))
    return out
