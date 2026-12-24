"""Turns trending searches into signals. The same rules serve the replay and the live feed."""
import json, os, re, unicodedata
HERE = os.path.dirname(os.path.abspath(__file__))
CFG = json.load(open(os.path.join(HERE, 'topics.json'), encoding='utf-8'))
EXCLUDE = re.compile(CFG['exclude'])
TOPICS = {t['id']: dict(t, rx=re.compile(t['re'])) for t in CFG['topics']}
H = 3600

def plain(s):
    s = unicodedata.normalize('NFKD', s.lower())
    return ''.join(c for c in s if not unicodedata.combining(c)).replace('ı', 'i').replace('ł', 'l').replace('đ', 'd')

def topic_of(text):
    p = plain(text)
    if EXCLUDE.search(p): return None
    return next((k for k, t in TOPICS.items() if t['rx'].search(p)), None)

def alerts(rows):
    """rows: {c, t (unix seconds), v, w}. One alert per topic and country until 24 quiet hours pass."""
    out, last = [], {}
    for r in sorted(rows, key=lambda r: r['t']):
        k = r.get('k') or topic_of(r['w'])
        if not k: continue
        a = last.get((k, r['c']))
        if a and r['t'] - a['end'] <= 24 * H:
            a['end'] = r['t']
            if r['v'] > a['v']: a['v'], a['w'] = r['v'], r['w']
            a['news'] += r.get('news', [])
        else:
            a = dict(k=k, c=r['c'], t=r['t'], end=r['t'], v=r['v'], w=r['w'], n=r.get('n'), news=list(r.get('news', [])))
            last[(k, r['c'])] = a; out.append(a)
    return out

def signals(al, usual):
    """usual: {topic: {country: alerts in the past year}}. No entry for a country means its script is not covered, so 'rare' is unknown."""
    out = []
    for k, t in TOPICS.items():
        A = sorted((a for a in al if a['k'] == k), key=lambda a: a['t'])
        for a in A:
            if a['n'] is None: a['n'] = usual.get(k, {}).get(a['c'])
        big, groups, used = t.get('big', 20000), [], set()
        if t['type'] == 'move' or t.get('chain'):                 # an idea crossing borders: up to 48 h between stops
            for i, a in enumerate(A):
                if groups and a['t'] - A[groups[-1][-1]]['t'] <= t.get('gap', 48) * H: groups[-1].append(i)
                else: groups.append([i])
            groups = [g for g in groups if len({A[i]['c'] for i in g}) >= 3]
        else:                                                     # one event: many countries inside a few hours
            need, win, total = t.get('need', 4), t.get('win', 3) * H, t.get('sum', 10000)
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
            if a['v'] >= big or (a['n'] is not None and a['n'] <= 2 and a['v'] >= 1000): out.append((k, [a]))
    return out
