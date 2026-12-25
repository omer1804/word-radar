"""Reads Google's "Trending now" feed for each country and writes live.json for the page.
Python standard library only. Usage: python collector/collect.py OUT_DIR   (OUT_DIR keeps state.json between runs)"""
import email.utils, hashlib, json, os, re, sys, time, urllib.error, urllib.request
import xml.etree.ElementTree as ET
import engine, market
HERE = os.path.dirname(os.path.abspath(__file__))
FEED = os.environ.get('TRENDS_URL', 'https://trends.google.com/trending/rss?geo={}')
KEEP = 14 * 86400

OFTEN = set('US GB IN IL DE FR BR MX ES IT TR JP CA AU AR CO ID PL NL ZA EG SA KR NG'.split())      # read every ten minutes; the rest wait about 16
PASS = 44      # a third of the countries every five minutes, so that each one is read about every 15 minutes

class Slow(Exception): pass

def fetch(geo):
    """One polite request. When Google says 'too many', stop asking instead of trying again."""
    req = urllib.request.Request(FEED.format(geo), headers={'User-Agent': 'Mozilla/5.0 (compatible; WordRadar; +https://github.com/omer1804/word-radar)'})
    try: return urllib.request.urlopen(req, timeout=12).read()
    except urllib.error.HTTPError as e:
        if e.code in (403, 429, 503): raise Slow(f'{e.code} {e.headers.get("Retry-After") or ""}'.strip())
        raise

def turn(C, st, now):
    """The countries to read in this pass: whoever has waited longest, and nobody twice within ten minutes (Google itself counts in ten-minute steps)."""
    age = lambda g: now - st['read'].get(g, 0)
    return sorted((g for g in C if age(g) > 570), key=lambda g: (g not in OFTEN, -age(g)))[:st['cap']]

def volume(s):
    m = re.match(r'([\d.,]+)\s*([KM]?)', s or '')
    return int(float(m[1].replace(',', '')) * {'': 1, 'K': 1000, 'M': 1000000}[m[2]]) if m else 0

def parse(geo, xml, now):
    out = []
    for it in ET.fromstring(xml).iter('item'):
        f, news = {}, []
        for el in it:
            tag = el.tag.split('}')[-1]
            if tag == 'news_item':
                n = {x.tag.split('}')[-1]: (x.text or '').strip() for x in el}
                if n.get('news_item_url', '').startswith('https://'): news.append([n.get('news_item_source') or 'News report', n['news_item_url'], n.get('news_item_title', '')[:160]])
            else: f[tag] = (el.text or '').strip()
        try: t = int(email.utils.parsedate_to_datetime(f['pubDate']).timestamp())
        except Exception: t = now
        if f.get('title') and now - 3 * 86400 < t <= now + 3600: out.append(dict(c=geo, t=min(t, now), v=volume(f.get('approx_traffic')), w=f['title'], news=news[:3]))
    return out

WEEK = 7 * 86400

def remember(h, r, now):
    """The history of one search in one country: [start, [[when seen, searches], ...], last seen in the list, reports]. Google's count is a step, so only the steps are kept."""
    k = r['c'] + '|' + r['w']; o = h.get(k)
    if o and r['t'] - o[0] > 20 * 3600: h[f'{k}|{o[0]}'] = o; o = None
    if not o: h[k] = [r['t'], [[now, r['v']]], now, r['news']]; return
    if r['v'] > o[1][-1][1]: o[1].append([now, r['v']])
    o[2] = now; o[3] = r['news'] or o[3]

def forget(h, now):
    """A day of everything, a week of what mattered."""
    many = {}
    for k in h: w = k.split('|')[1].lower(); many[w] = many.get(w, 0) + 1
    keep = lambda k, o: now - o[0] < WEEK and (now - o[2] < 26 * 3600 or o[1][-1][1] >= 1000 or many[k.split('|')[1].lower()] > 2 or engine.topic_of(k.split('|')[1], [x[2] for x in o[3]]))
    return {k: o for k, o in h.items() if now - o[2] < 26 * 3600 or keep(k, o)}

def title(k, g, C):
    cs = list(dict.fromkeys(a['c'] for a in g)); lab = engine.TOPICS[k]['label']
    return f'{lab} searches in ' + (C[cs[0]][0] if len(cs) == 1 else f'{len(cs)} countries')

def publish(st, out, C, usual, now):
    for r in st['rows']: r['k'] = engine.topic_of(r['w'], [x[2] for x in r['news'] if len(x) > 2 and x[2]])
    st['rows'] = [r for r in st['rows'] if r['k']]
    S = []
    for k, g in engine.signals(engine.alerts(st['rows']), usual, live=True):
        news, urls = [], set()
        for a in sorted(g, key=lambda a: -a['v']):
            for x in a['news']:
                if x[1] not in urls and len(news) < 4: urls.add(x[1]); news.append(x)
        S.append(dict(id=f"{k}-{g[0]['c']}-{g[0]['t']}".lower(), k=k, name=(lambda n: n if n.isascii() else '')(engine.service(g[0]['w'])) if k == 'down' else '', type=engine.TOPICS[k]['type'], title=title(k, g, C), rows=[[a['c'], a['t'], a['v'], a['n'], None, a['w']] for a in g], note='', verdict='news' if news else 'open', src=news, why='', grow=[]))
    live = dict(mode='live', start=max(st['first'] - 86400, now - KEEP), end=max(st['read'].values()), newest=max(st['seen'].values(), default=now), every=5, total=sum(st['days'].values()), countries=sum(now - t < 3600 for t in st['read'].values()), signals=S)
    for n, d in (('live.json', live), ('now.json', dict(end=max(st['read'].values()), c=st['hot'], r=st['read'])), ('state.json', st)): json.dump(d, open(os.path.join(out, n), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    today, week, lands = market.boards(st, usual, now); os.makedirs(os.path.join(out, 'c'), exist_ok=True)
    for n, d in (('board.json', today), ('week.json', week), ('state.json', st), *((f'c/{c}.json', x) for c, x in lands.items())): json.dump(d, open(os.path.join(out, n), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    return S

def main(out):
    now = int(time.time()); os.makedirs(out, exist_ok=True); sp = os.path.join(out, 'state.json')
    try: st = json.load(open(sp, encoding='utf-8'))
    except Exception: st = dict(first=now, rows=[], seen={}, days={})
    for k, d in (('read', {}), ('hot', {}), ('log', []), ('h', {}), ('h0', now)): st.setdefault(k, d)
    if not st['h']:                                          # first time: start from what is already known
        for r in st['rows']: remember(st['h'], dict(r, news=[x if len(x) > 2 else [*x, ''] for x in r['news']]), r['t'])
    if st.get('plan') != PASS: st['plan'] = st['cap'] = PASS
    C = json.load(open(os.path.join(HERE, '..', 'site', 'data', 'places.json'), encoding='utf-8'))['c']
    usual = json.load(open(os.path.join(HERE, 'usual.json')))
    ok, bad, plan = 0, {}, turn(C, st, now)
    miss = 0
    for geo in plan:
            try: items = parse(geo, fetch(geo), now)
            except Slow as e: bad['limit'] = str(e); break
            except Exception as e: bad[geo] = str(e)[:80]; miss += 1
            if geo in bad:
                if miss >= 3: bad['limit'] = 'three failures in a row'; break
                continue
            miss = 0
            ok += 1; st['read'][geo] = now; time.sleep(.25)
            st['hot'][geo] = [[r['w'], r['t'], r['v'], *(r['news'][0] if r['news'] else ['', '', '']), engine.topic_of(r['w'], [x[2] for x in r['news'] if x[2]]) or ''] for r in sorted(items, key=lambda r: -r['t'])[:10]]
            for r in items:
                remember(st['h'], r, now)
                h = hashlib.md5(f"{geo}|{r['w']}|{r['t'] // 86400}".encode()).hexdigest()[:10]
                if h not in st['seen']:
                    st['seen'][h] = r['t']; d = str(r['t'] // 86400); st['days'][d] = st['days'].get(d, 0) + 1
                k = engine.topic_of(r['w'], [x[2] for x in r['news'] if x[2]])
                if not k: continue
                old = next((o for o in st['rows'] if o['c'] == geo and o['w'] == r['w'] and abs(o['t'] - r['t']) < 86400), None)
                if old: old['v'] = max(old['v'], r['v']); old['news'] = r['news'] or old['news']
                else: st['rows'].append(dict(r, k=k))
    st['cap'] = max(10, st['cap'] // 2) if 'limit' in bad else min(PASS, st['cap'] + 5)      # ease off when told to, then feel the way back up
    st['log'] = (st['log'] + [[now, len(plan), ok, bad.get('limit', ''), int(time.time()) - now, st['cap']]])[-300:]
    if plan and not ok: json.dump(st, open(sp, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':')); print('No country could be read:', dict(list(bad.items())[:3])); sys.exit(3)
    st['rows'] = [r for r in st['rows'] if now - r['t'] < KEEP]
    st['h'] = forget(st['h'], now)
    st['seen'] = {h: t for h, t in st['seen'].items() if now - t < 4 * 86400}
    st['days'] = {d: n for d, n in st['days'].items() if now // 86400 - int(d) < 14}
    S = publish(st, out, C, usual, now)
    print(f'{ok} of {len(plan)} countries read, {len(st["rows"])} matching searches, {len(S)} signals', bad if len(bad) < 6 else list(bad)[:6])
if __name__ == '__main__': main(sys.argv[1] if len(sys.argv) > 1 else 'out')
