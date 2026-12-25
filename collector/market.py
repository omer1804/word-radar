"""Turns the searches of the past week into stories: one word, or one question, that several countries may be asking about.
Everything shown about a story comes from here: how much it is searched, how it moved, where, and how likely it looks to become something real."""
import hashlib, math, re
import engine
H = 3600
URL_SPORT = re.compile(r'sport|espn|goal\.com|//(www\.)?(marca|as|ole|mundodeportivo|gazzetta|lequipe|kicker|transfermarkt|sofascore|flashscore|livescore|onefootball|bleacherreport|theathletic|cbssports|si|nba|nfl|nhl|mlb|fifa|uefa|ufc|kooora|yallakora|filgoal|btolat|cricbuzz|espncricinfo|cricket|wisden|besoccer|championat|matchtv|fanatik|fotomac|olympics|formula1|motorsport|autosport|wwe|90min|foottheball|footmercato|rmcsport|sport5|one)\.|kora|futbol|futebol|football|soccer|fussball|calcio|basket|cricket|/(deportes?|esportes?|desporto|sports?|deporte|urheilu|sporten)/|golf|tennis|boxing|/nba|/nfl|betting|odds')
SPORT = re.compile(r"\bvs\.?\b|\bv\b|\bx\b|premier league|la ?liga|\bliga\b|serie a\b|bundesliga|champions league|europa league|\bcopa\b|\bcup\b|\bnba\b|\bnfl\b|\bmlb\b|\bnhl\b|\bufc\b|\bipl\b|\bt20|\bodi\b|\bwnba\b|\bmma\b|\bwwe\b|\bfifa\b|\buefa\b|\bfc\b|\bcf\b|\bsk\b|football|soccer|futbol|futebol|fussball|calcio|voetbal|cricket|wicket|batting|bowler|midfielder|striker|goalkeeper|\bcoach\b|quarterback|touchdown|playoff|halftime|half-time|knockout|heavyweight|\bfk\b|\bkupa\b|eredivisie|feyenoord|boxing|tennis|grand prix|formula 1|\bf1\b|olympi|transfer (news|window)|\btransfer\b|loan (deal|move)|matchday|kick-?off|lineups?|entrenador|goleador|delantero|fichaje|partido|jogador|escalacao|zagueiro|atacante|gols?\b|\bgoles\b|allenatore|attaccante|joueur|entraineur|ligue 1|mercato|stormer|spieler|trainer|tabelle|maclar|\bmac[iı]?\b|teknik direktor|\bgol\b|super lig|mecz|pilkar|zawodnik|trener|zapas|utkani|meccs|fotbal|\bmeci\b|матч|футбол|хокке|нхл|нба|тренер|нападающ|клуб|турнир|чемпионат|дерби|مباراة|مباريات|الدوري|كاس|كأس|هدف|مدرب|لاعب|برشلونة|ريال مدريد|الاهلي|الزمالك|النصر|الهلال ضد|試合|選手|野球|サッカー|監督|リーグ|バスケ|駅伝|競馬|箱根|선수|감독|축구|야구|리그|경기 결과|球|מאמן|ליגת|ליגה|כדורגל|כדורסל|שער ניצחון|מכבי|הפועל|בית\"ר|arsenal|chelsea|liverpool|man(chester)? (united|city|utd)|tottenham|newcastle united|real madrid|barcelona|atletico|bayern|dortmund|juventus|\binter\b|\bmilan\b|napoli|\bpsg\b|benfica|galatasaray|fenerbahce|besiktas|trabzonspor|flamengo|palmeiras|corinthians|boca juniors|river plate|lakers|celtics|knicks|spurs|warriors|mavericks|cowboys|packers|broncos|wembanyama|lebron|doncic|curry|ronaldo|messi|mbappe|yamal|vinicius|haaland")
URL_SHOW = re.compile(r'//(www\.)?(variety|hollywoodreporter|deadline|imdb|tmz|people|eonline|etonline|movieweb|collider|screenrant|cbr|rottentomatoes|billboard|pitchfork|rollingstone|vulture|ew|gamespot|ign|kotaku|polygon|pcgamer|eurogamer|gamesradar|radiotimes|digitalspy|tvline|justwatch|koimoi|pinkvilla|filmfare|soompi|allkpop|natalie|allocine|filmweb|hola|quien|purepeople|closermag|voici|gala|promiflash|bunte)\.|entertainment|/(celebrit|showbiz|tv|movies?|cinema|music|gaming|games|series|famosos|farandula|entretenimiento|entretenimento|espectaculos|spettacoli|people|kultur-unterhaltung|unterhaltung|rozrywka|magazin|lifestyle)/')
SHOW = re.compile(r"\bmovies?\b|\bfilms?\b|box office|netflix|disney|\bhbo\b|season \d|season finale|\bepisode|trailer|\bcast\b|\bactor\b|\bactress\b|\bsinger\b|\balbum\b|\bsong|lyrics|concert|grammy|oscar|emmy|k-?pop|\bidol\b|reality|bigg boss|bachelor|snl|star wars|marvel|avengers|harry potter|home alone|emily in paris|wednesday|stranger things|playstation|\bps5\b|xbox|nintendo|steam (sale|winter)|epic games|roblox|fortnite|minecraft|\bgta\b|serie de|telenovela|actriz|cantante|pelicula|novela|\bator\b|\batriz\b|cantor|acteur|actrice|chanteu|schauspieler|sangerin|filmie|aktor|serial|oyuncu|\bdizi|sarkici|актер|актрис|певиц|певец|сериал|фильм|концерт|مسلسل|فيلم|فنان|فنانة|المطرب|حفلة|映画|ドラマ|女優|俳優|歌手|アニメ|紅白|배우|가수|드라마|콘서트|電影|演唱會|歌手|שחקנית?|זמרת?|סדרה|הישרדות|האח הגדול")
DULL = re.compile(r"weather|admit card|answer key|hall ticket|exam (city|date|result|schedule|slip)|\brrb\b|\bssc\b|\bupsc\b|merit list|^tiempo$|forecast|\bclima\b|\btiempo (hoy|manana)|el tiempo|previsao do tempo|\bmeteo\b|\bwetter\b|\bhava durumu|\bpogoda\b|\bpocasi\b|\bpocasie\b|\bvreme|\bidojaras|\bcuaca|thoi tiet|погода|天気|날씨|天氣|الطقس|درجة حرارة|מזג האוויר|\bcalendar|\bkalender|horoscop|zodiac|lottery|\bloto|\blotto|loteria|loteries|powerball|mega millions|quiniela|sinuano|baloto|mega.?sena|xo so|xsm|kqxs|togel|\bpmu\b|arrivee du jour|prayer time|اذان|أذان|مواقيت|christmas|merry|\bxmas|navidad|natal\b|noel\b|weihnacht|natale|craciun|kerst|\bjul(e|en|aften)?\b|vanoce|vianoce|karacsony|boxing day|new year|2027$|рождеств|новый год|с новым|クリスマス|크리스마스|聖誕|عيد الميلاد|القمر|full moon|cold moon|tv schedule|tv guide|programme tv|programa(cion)? tv|login|^facebook$|^youtube$|^google$|^instagram$|^whatsapp$|^gmail$|translate|traductor|tradut|^chatgpt$|^clock$|calculator|speed ?test|\bmaps?$|\bcanli\b|\btv heute|climatempo|en vivo$|live ?stream|^live$|near me|wordle|connections hint|strands hint|crossword|sudoku|quiz|^news$|^latest news|noticias (hoy|de hoy)|^nachrichten|^новости$|^חדשות$|^اخبار|holiday$|opening hours|store hours|open (on )?christmas|school holiday")

def sort_out(w, news):
    """Where a search belongs: one of the six subjects, 'world' for other news, 'fun' for sport and shows, '' for routine such as the weather."""
    heads = [n[2] for n in news if len(n) > 2 and n[2]]; p = engine.plain(w); k = engine.topic_of(w, heads)
    if k and not (DULL.search(p) and engine.topic_of(w) is None): return k, engine.TOPICS[k]['cat']      # 'christmas' stays routine even on the day of a storm
    if DULL.search(p) or not heads: return '', ''
    n = [bool(URL_SPORT.search(x[1].lower()) or SPORT.search(engine.plain(x[2])) or URL_SHOW.search(x[1].lower()) or SHOW.search(engine.plain(x[2]))) for x in news if len(x) > 2]
    return '', 'fun' if SPORT.search(p) or SHOW.search(p) or sum(n) * 2 >= len(n) else 'world'

STOP = {'es': 'el los las una del tras por que con para su al más se un es lo como la de en y', 'pt': 'não uma dos das após em com para que ao mais são da do na no um o os as é e de por sob', 'fr': 'le les des une dans après pour sur du est au aux qui à en et la un se de pas plus son sa', 'en': 'the of to in and for on after with as is at from by over his her how why what says are be it s',
 'de': 'der die das und mit für auf im ist den von zu ein eine nach bei wird nicht es', 'it': 'il lo gli della dei che per con una nel non di del la è da sul dopo alla i', 'nl': 'de het een van met voor op en is niet dat na bij uit', 'ro': 'și în la de pe cu din care un o au pentru', 'pl': 'w na z do się nie i po za o jest', 'x': 'och att som är på og til av med ikke ve bir için ile yang dan di'}
STOP = {k: set(v.split()) for k, v in STOP.items()}

def tongue(x):
    """A rough guess at the language of a headline, so that people see one they can read when there is one."""
    if re.search('[א-ת]{2}', x): return 'he'
    if re.search('[ء-ي]{2}', x): return 'ar'
    w = re.findall(r"[^\W\d_]+", x.lower()); n = {k: sum(i in v for i in w) for k, v in STOP.items()}; b = max(n, key=n.get)
    if re.search('[ãõ]', x.lower()): b, n['pt'] = 'pt', 99
    if re.search('[ñ¿¡]', x.lower()): b, n['es'] = 'es', 99
    return b if b in ('es', 'pt', 'fr', 'en') and n[b] and sorted(n.values())[-2] < n[b] else ''

norm = lambda w: ''.join(re.findall(r'[^\W_]+', engine.plain(w)))

CYR = {**dict(zip('абвгдеёжзийклмнопрстуфхцчшщъыьэюяіїєґў', 'a b v g d e e zh z i i k l m n o p r s t u f h ts ch sh sch a y  e u a i i e g u'.replace('  ', ' _ ').split())), 'ь': ''}
COMMON = set('missi misil raket rakiet drone drony attac attaq ataqu ataka strik kille death dead morts muert morte killi injur wound heavy sever winte storm tempe torme flood inund alert warni avviz aviso power outag black apago corte light fire incen explo blast bomb sirac terre sismo tembl quake earth magni cutre zemle selec seism erdbe tremo epice richt today hoy ahora latest news video photo watch after before about their there where which could would their people offic polic gover presi minis natio russi rossi ruske ruska ruski ruso rusia russe ukrai ukrain milit armee force thous perso perso perso famil fathe child women first secon since durin entre sobre desde hasta contr depoi sobre todos otros nuevo nueva nieuw nouve cette avoir jusqu perio repor says said confi sourc stat state count citta ciuda cidad ville chris navid natal weihn noche decem dicie dezem tempo clima weath seaso years anno weeks month hours horas ore ltime'.split())

def gist(news):
    """The names in the headlines, cut short and written in Latin letters, so that Finland, Finlandia and Финляндия meet."""
    out = set()
    for n in news:
        x = ''.join(CYR.get(c, c) for c in (n[2] or '').lower())
        out |= {w[:5] for w in re.findall(r'[^\W\d_]{4,}', engine.plain(x))}
    return out - COMMON

def one(k, a, b):
    """One event? The rules of the topic, and when both searches lead to reports, the reports must name the same thing."""
    if not engine.same(k, a, b): return False
    if engine.TOPICS[k].get('link') != 'near' or not a['g'] or not b['g'] or engine.subject(k, a['w']) & engine.subject(k, b['w']): return True
    return len(a['g'] & b['g']) >= (2 if a['l'] == b['l'] else 1)

class Sets:
    def __init__(s, n): s.p = list(range(n)); s.words = [None] * n
    def find(s, i):
        while s.p[i] != i: s.p[i] = s.p[s.p[i]]; i = s.p[i]
        return i
    def join(s, i, j, most=99):
        i, j = s.find(i), s.find(j)
        if i == j or len(s.words[i] | s.words[j]) > most: return
        s.p[j] = i; s.words[i] |= s.words[j]

def at(series, t):
    v = 0
    for x, n in series:
        if x > t: break
        v = n
    return v

def level(s, t):
    """One to five bars, from facts that can be checked, and the facts themselves."""
    rows = [r for r in s['rows'] if r['s'][0][0] <= t]
    if not rows: return 1, []
    v = sum(at(r['s'], t) for r in rows); before = sum(at(r['s'], t - 2 * H) for r in rows); n = len({r['c'] for r in rows}); why = []; p = 0
    if before and v >= 2 * before: x = v / before; p += 2 if x >= 5 else 1; why.append(['grow', round(x) if x >= 3 else round(x, 1)])
    if n >= 2: p += 2 if n >= 4 else 1; why.append(['many', n])
    if v >= 10000: p += 2 if v >= 50000 else 1; why.append(['big', v])
    if s['k']: p += 1; why.append(['kind', s['k']])
    if s['rare']: p += 1; why.append(['rare', s['rows'][0]['c']])
    if s['cat'] == 'fun': p = min(p, 1); why = [x for x in why if x[0] != 'kind'] + [['fun', 0]]
    return max(1, min(5, 1 + p)), why

def stories(h, usual, now):
    E = []
    for key, o in h.items():
        c, w = key.split('|')[:2]; k, cat = sort_out(w, o[3])
        if cat: E.append(dict(c=c, w=w, t=o[0], s=o[1], end=o[2], news=o[3], k=k, cat=cat, n=norm(w), g=gist(o[3]) if k else set(), l=tongue(' '.join(n[2] for n in o[3]))))
    E.sort(key=lambda e: e['t']); S = Sets(len(E)); S.words = [{e['n']} for e in E]
    last = {}
    for i, e in enumerate(E):                                             # the same word, wherever it is typed
        j = last.get((e['n'], e['k']))
        near = e['k'] and engine.TOPICS[e['k']].get('link') == 'near'
        if j is not None and e['t'] - E[j]['t'] < (6 if near else 48) * H and (not near or one(e['k'], E[j], e)): S.join(j, i)
        last[e['n'], e['k']] = i
    urls = {}
    for i, e in enumerate(E):                                             # other words that lead to the same report
        for x in e['news']:
            j = urls.get(x[1])
            if j is not None and E[j]['cat'] == e['cat'] and E[j]['k'] == e['k'] and e['t'] - E[j]['t'] < 24 * H: S.join(j, i, 6)
            urls[x[1]] = i
    by = {}
    for i, e in enumerate(E):
        if e['k']: by.setdefault(e['k'], []).append(i)
    for k, I in by.items():                                               # the same event in other languages, by the rules of its topic
        if engine.TOPICS[k].get('solo'): continue
        for a, i in enumerate(I):
            for j in I[a + 1:]:
                gap = E[j]['t'] - E[i]['t']; near = engine.TOPICS[k].get('link') == 'near'
                if gap > (24 if near else 6) * H: break
                if near and gap > 3 * H:                                         # a story that goes on for hours: only if the reports clearly agree
                    if len(E[i]['g'] & E[j]['g']) >= (3 if k == 'storm' else 2) and k != 'quake': S.join(i, j)
                    continue
                if (k == 'down' and engine.service(E[i]['w']) == engine.service(E[j]['w'])) or (k != 'down' and one(k, E[i], E[j])): S.join(i, j)
    G = {}
    for i, e in enumerate(E): G.setdefault(S.find(i), []).append(e)
    out = []
    for g in G.values():
        rows = {}
        for e in sorted(g, key=lambda e: -e['s'][-1][1]):                      # one row per country: its biggest search
            r = rows.setdefault(e['c'], dict(c=e['c'], w=e['w'], t=e['t'], s=e['s'], end=e['end'])); r['t'] = min(r['t'], e['t']); r['end'] = max(r['end'], e['end'])
        rows = sorted(rows.values(), key=lambda r: r['t']); top = max(rows, key=lambda r: r['s'][-1][1]); f = g[0]
        news, seen = [], set()
        for e in sorted(g, key=lambda e: (e['w'] != top['w'], -e['s'][-1][1])):
            for x in e['news']:
                if x[1] in seen or not x[2]: continue
                seen.add(x[1]); l = tongue(x[2])
                if len(news) < 3 or (l and l not in {y[3] for y in news} and len(news) < 8): news.append([*x[:3], l])
        n = usual.get(f['k'], {}).get(rows[0]['c']) if f['k'] else None
        out.append(dict(id=hashlib.md5(f"{f['c']}|{f['n']}|{f['t'] // 86400}".encode()).hexdigest()[:8], w=top['w'], k=f['k'], cat=f['cat'], name=engine.service(top['w']) if f['k'] == 'down' and engine.service(top['w']).isascii() else '',
            rare=n is not None and n <= 2, rows=rows, also=[x for x in dict.fromkeys(e['w'] for e in sorted(g, key=lambda e: -e['s'][-1][1])) if norm(x) != norm(top['w'])][:6], news=news))
    return out

def quote(s, now):
    """The numbers of one story at this moment."""
    V = lambda t: sum(at(r['s'], t) for r in s['rows']); steps = sorted({x for r in s['rows'] for x, _ in r['s']})
    line, prev = [], 0
    for t in steps:
        v = V(t)
        if v != prev: line.append([t, v]); prev = v
    v, h2, day = V(now), V(now - 2 * H) or V(line[0][0] + 900), V(now - 24 * H);         # a word first seen an hour ago is compared with its first quarter of an hour
    lv, why = level(s, now)
    t0 = min(r['t'] for r in s['rows']); move = 'new' if now - t0 < 1.5 * H else 'up' if v > h2 > 0 else 'cool' if now - line[-1][0] > 8 * H else 'flat'
    return dict(v=v, h2=h2, d=day, line=line[-60:], lv=lv, why=why, move=move, born=t0, last=line[-1][0], live=sum(now - r['end'] < 40 * 60 for r in s['rows']))

def heat(q, now):
    return (min(2.5, math.log2(q['v'] / q['h2'])) if q['h2'] and q['move'] != 'new' else 0) + q['lv'] * 1.1 + math.log10(q['v'] + 1) * .5 - min(now - q['last'], now - q['born']) / H * .2 - (now - q['born']) / H * .12 + (1.5 if q['move'] == 'new' else 0)

def record(S, now):
    """How the bars did: of the stories that had this many one hour after they appeared, how many went on to triple or to reach two more countries in the next hours."""
    out = {i: [0, 0] for i in range(1, 6)}
    for s in S:
        born = min(r['s'][0][0] for r in s['rows']); t = born + H
        if not 10 * H < now - born < 7 * 86400 or s['cat'] == 'fun': continue
        lv, _ = level(s, t); V = lambda t: sum(at(r['s'], t) for r in s['rows']); C = lambda t: len({r['c'] for r in s['rows'] if r['s'][0][0] <= t})
        out[lv][0] += 1; out[lv][1] += V(now) >= 3 * V(t) or C(now) >= C(t) + 2
    return out

CATS = ['biz', 'nature', 'outage', 'safety', 'health', 'rumour', 'world', 'fun']

def pulse(h, keep, now):
    """New searches per half hour and subject. Kept for a week, so that the lines can be drawn."""
    slot = lambda t: int(t // 1800); n = {}
    for key, o in h.items():
        if now - o[0] > 25 * H: continue
        cat = sort_out(key.split('|')[1], o[3])[1]
        if cat: n.setdefault(slot(o[0]), {}).setdefault(cat, 0); n[slot(o[0])][cat] += 1
    for k, v in n.items():
        if k > slot(now - 24 * H): keep[str(k)] = [v.get(c, 0) for c in CATS]
    for k in [k for k in keep if int(k) < slot(now - 7 * 24 * H)]: del keep[k]
    return keep

def pack(s, q):
    """One story as the page reads it, short names to keep the file small."""
    d = dict(i=s['id'], w=s['w'], c=s['cat'], v=q['v'], p=q['h2'], d=q['d'], l=q['lv'], y=q['why'], m=q['move'], b=q['born'], u=q['last'], n=s['news'], s=q['line'],
        r=[[r['c'], r['t'], r['s'][-1][1], r['w'] if r['w'] != s['w'] else 0] for r in s['rows'][:40]])
    if s['k']: d['k'] = s['k']
    if s['name']: d['x'] = s['name']
    if s['also']: d['a'] = s['also']
    if q['live'] == 0: d['o'] = 1                  # no longer in any list
    return d

def boards(st, usual, now):
    """What the page needs: today's board, the rest of the week, and one list per country."""
    S = stories(st['h'], usual, now)
    for s in S: s['q'] = quote(s, now)
    today = [s for s in S if now - s['q']['last'] < 25 * H]; order = lambda s: -heat(s['q'], now)
    main = sorted((s for s in today if s['cat'] != 'fun'), key=order); fun = sorted((s for s in today if s['cat'] == 'fun'), key=order)
    pick = {s['id']: s for s in main[:330] + fun[:60] + sorted(main, key=lambda s: -s['q']['v'])[:80] + sorted(main, key=lambda s: -len(s['rows']))[:60] + sorted(main, key=lambda s: -s['q']['born'])[:120] + [s for s in main if s['q']['lv'] >= 3]}
    old = sorted((s for s in S if s['id'] not in pick and s['cat'] != 'fun' and (s['q']['lv'] >= 3 or s['q']['v'] >= 5000)), key=lambda s: (-s['q']['lv'], -s['q']['v']))[:250]
    where = {}
    for s in S:
        for r in s['rows']: where[r['c'], norm(r['w'])] = s['id']
    lands = {}
    for key, o in st['h'].items():
        c, w = key.split('|')[:2]; n = o[3][0] if o[3] else ['', '', '']; lands.setdefault(c, []).append([w, o[0], o[1][-1][1], *n, where.get((c, norm(w)), '')])
    for c in lands: lands[c] = sorted(lands[c], key=lambda x: -x[1])[:70] + sorted((x for x in lands[c]), key=lambda x: -x[2])[:30]; lands[c] = [list(x) for x in dict.fromkeys(tuple(x) for x in lands[c])]
    st['pulse'] = pulse(st['h'], st.get('pulse', {}), now); end = max(st['read'].values())
    top = {}
    for s in main:
        for r in s['rows']: top[r['c']] = max(top.get(r['c'], 0), s['q']['lv'] * 10 + (s['q']['move'] in ('new', 'up')))
    head = dict(end=end, start=st['first'], full=st['h0'], total=sum(st['days'].values()), day=sum(now - o[0] < 24 * H for o in st['h'].values()), hour=sum(now - o[1][0][0] < H for o in st['h'].values()), countries=sum(now - t < H for t in st['read'].values()), pulse=[[int(k) * 1800, *v] for k, v in sorted(st['pulse'].items(), key=lambda x: int(x[0]))], cats=CATS, record=record(S, now), lands=top)
    return dict(head, s=[pack(s, s['q']) for s in sorted(pick.values(), key=order)]), dict(end=end, s=[pack(s, s['q']) for s in old]), lands
