"""Reads Google's "Trending now" feed for each country and writes live.json for the page.
Python standard library only. Usage: python collector/collect.py OUT_DIR   (OUT_DIR keeps state.json between runs)"""
import concurrent.futures as cf, email.utils, hashlib, json, os, re, sys, time, urllib.request
import xml.etree.ElementTree as ET
import engine
HERE = os.path.dirname(os.path.abspath(__file__))
FEED = os.environ.get('TRENDS_URL', 'https://trends.google.com/trending/rss?geo={}')
KEEP = 14 * 86400

def fetch(geo):
    for wait in (0, 5, 20):
        time.sleep(wait)
        try:
            req = urllib.request.Request(FEED.format(geo), headers={'User-Agent': 'Mozilla/5.0 (compatible; WordRadar)'})
            return geo, urllib.request.urlopen(req, timeout=20).read()
        except Exception as e: err = e
    return geo, err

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
                if n.get('news_item_url', '').startswith('https://'): news.append([n.get('news_item_source') or 'News report', n['news_item_url']])
            else: f[tag] = (el.text or '').strip()
        try: t = int(email.utils.parsedate_to_datetime(f['pubDate']).timestamp())
        except Exception: t = now
        if f.get('title') and now - 3 * 86400 < t <= now + 3600: out.append(dict(c=geo, t=min(t, now), v=volume(f.get('approx_traffic')), w=f['title'], news=news[:3]))
    return out

def title(k, g, C):
    cs = list(dict.fromkeys(a['c'] for a in g)); lab = engine.TOPICS[k]['label']
    return f'{lab} searches in ' + (C[cs[0]][0] if len(cs) == 1 else f'{len(cs)} countries')

def main(out):
    now = int(time.time()); os.makedirs(out, exist_ok=True); sp = os.path.join(out, 'state.json')
    try: st = json.load(open(sp, encoding='utf-8'))
    except Exception: st = dict(first=now, rows=[], seen={}, days={})
    C = json.load(open(os.path.join(HERE, '..', 'site', 'data', 'replay.json'), encoding='utf-8'))['c']
    usual = json.load(open(os.path.join(HERE, 'usual.json')))
    ok, bad, hot = 0, {}, {}
    with cf.ThreadPoolExecutor(4) as ex:
        for geo, x in ex.map(fetch, C):
            if isinstance(x, Exception): bad[geo] = str(x); continue
            try: items = parse(geo, x, now)
            except ET.ParseError as e: bad[geo] = str(e); continue
            ok += 1; hot[geo] = [[r['w'], r['t'], r['v'], *(r['news'][0] if r['news'] else [])] for r in sorted(items, key=lambda r: -r['t'])[:10]]
            for r in items:
                h = hashlib.md5(f"{geo}|{r['w']}|{r['t'] // 86400}".encode()).hexdigest()[:10]
                if h not in st['seen']:
                    st['seen'][h] = r['t']; d = str(r['t'] // 86400); st['days'][d] = st['days'].get(d, 0) + 1
                k = engine.topic_of(r['w'])
                if not k: continue
                old = next((o for o in st['rows'] if o['c'] == geo and o['w'] == r['w'] and abs(o['t'] - r['t']) < 86400), None)
                if old: old['v'] = max(old['v'], r['v']); old['news'] = r['news'] or old['news']
                else: st['rows'].append(dict(r, k=k))
    if not ok: sys.exit(f'No country could be read. First errors: {dict(list(bad.items())[:3])}')
    st['rows'] = [r for r in st['rows'] if now - r['t'] < KEEP]
    st['seen'] = {h: t for h, t in st['seen'].items() if now - t < 4 * 86400}
    st['days'] = {d: n for d, n in st['days'].items() if now // 86400 - int(d) < 14}
    S = []
    for k, g in engine.signals(engine.alerts(st['rows']), usual, live=True):
        news, urls = [], set()
        for a in sorted(g, key=lambda a: -a['v']):
            for s, u in a['news']:
                if u not in urls and len(news) < 4: urls.add(u); news.append([s, u])
        S.append(dict(id=f"{k}-{g[0]['c']}-{g[0]['t']}".lower(), k=k, name=(lambda n: n if n.isascii() else '')(engine.service(g[0]['w'])) if k == 'down' else '', type=engine.TOPICS[k]['type'], title=title(k, g, C), rows=[[a['c'], a['t'], a['v'], a['n'], None, a['w']] for a in g], note='', verdict='news' if news else 'open', src=news, why='', grow=[]))
    live = dict(mode='live', start=max(st['first'] - 86400, now - KEEP), end=now, newest=max(st['seen'].values(), default=now), every=5, total=sum(st['days'].values()), countries=ok, signals=S)
    for n, d in (('live.json', live), ('now.json', dict(end=now, c=hot)), ('state.json', st)): json.dump(d, open(os.path.join(out, n), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print(f'{ok} countries read, {len(bad)} failed, {len(st["rows"])} matching searches, {len(S)} signals', bad if len(bad) < 6 else list(bad)[:6])
if __name__ == '__main__': main(sys.argv[1] if len(sys.argv) > 1 else 'out')
