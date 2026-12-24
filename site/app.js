{
const $ = s => document.querySelector(s), $$ = s => [...document.querySelectorAll(s)];
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c])), safe = u => /^https:\/\//.test(u || '') ? esc(u) : '#';
const ls = { get(k, d) { try { return JSON.parse(localStorage.getItem('wr4-' + k)) ?? d } catch { return d } }, set(k, v) { try { localStorage.setItem('wr4-' + k, JSON.stringify(v)) } catch { } } };
const still = matchMedia('(prefers-reduced-motion:reduce)').matches, H = 3600, DAY = 86400, KINDS = ['now', 'move', 'down'], HOME = 'https://omer1804.github.io/word-radar/', LIVE = document.documentElement.dataset.live, V = document.documentElement.dataset.v ? '?v=' + document.documentElement.dataset.v : '';
const LANGS = { en: 'English', he: 'עברית', ar: 'العربية', es: 'Español', pt: 'Português', fr: 'Français' }, FONT = { he: 'Heebo', ar: 'Noto+Sans+Arabic' };
let D, C, S = [], by = {}, T = 0, sel = null, ctry = null, cat = 'all', page = 'map', playing = false, speed = 1, stop = 0, utc = ls.get('utc', !LIVE), view = ls.get('view', 'flat'), wc = ls.get('wc', []), wt = ls.get('wt', []), all = false, sig = '', L = { u: {} }, lang = 'en', replay, fresh = null, hot = null, words1 = ls.get('hot', true);
/* ---------- language ---------- */
const t = (k, v) => String(L.u[k] ?? k).replace(/\{(\w)\}/g, (_, x) => v?.[x] ?? ''), loc = () => lang === 'ar' ? 'ar-u-nu-latn' : lang === 'en' ? 'en-GB' : lang === 'pt' ? 'pt-BR' : lang, F$ = {};
const fmt = o => F$[lang + JSON.stringify(o)] ||= new Intl.DateTimeFormat(loc(), o), num = (n, o) => new Intl.NumberFormat(loc(), o).format(n), tz = () => utc ? { timeZone: 'UTC' } : {};
const nm = c => { if (lang === 'en') return C[c]?.[0] || c; try { return new Intl.DisplayNames([loc()], { type: 'region' }).of(c) } catch { return C[c]?.[0] || c } };
const cn = n => { const c = L.u.cn || {}; return (n === 2 && c.two || c[new Intl.PluralRules(loc()).select(n)] || c.other || '{n}').replace('{n}', num(n)) };
const day = x => fmt({ day: 'numeric', month: 'short', ...tz() }).format(x * 1000), clock = x => fmt({ hour: '2-digit', minute: '2-digit', hourCycle: 'h23', ...tz() }).format(x * 1000), full = x => day(x) + ', ' + clock(x);
const vol = v => '\u2066' + vol0(v) + '\u2069', vol0 = v => v >= 1e6 ? num(v, { notation: 'compact', compactDisplay: 'long' }) + '+' : num(v) + '+', unit = (n, u) => '+' + num(n, { style: 'unit', unit: u, unitDisplay: 'short' }), gap = s => s < 90 * 60 ? unit(Math.round(s / 60), 'minute') : s < 48 * H ? unit(Math.round(s / H), 'hour') : unit(Math.round(s / DAY), 'day');
const ago0 = s => { const m = Math.max(0, Math.round(s / 60)), f = new Intl.RelativeTimeFormat(loc(), { numeric: 'always' }); return m < 1 ? new Intl.RelativeTimeFormat(loc(), { numeric: 'auto' }).format(0, 'second') : m < 90 ? f.format(-m, 'minute') : m < 2880 ? f.format(-Math.round(m / 60), 'hour') : f.format(-Math.round(m / 1440), 'day') }, ago = s => ago0(s).replace(/ \(\d+\)/, '');
const txt = (k, id, d) => L.r?.[k]?.[id] || d || '', cap = s => s[0].toUpperCase() + s.slice(1);
const place1 = s => { const l = lands(s); return l.length < 2 ? nm(s.rows[0][0]) : cn(l.length) }, title = s => s.title && D.mode !== 'live' ? txt('t', s.id, s.title) : s.name ? t('ttld', { x: cap(s.name), p: place1(s) }) : t('ttl', { x: topic(s.k), p: place1(s) });
const lands = (s, t = T) => [...new Set(s.rows.filter(r => r[1] <= t).map(r => r[0]))], lastT = (s, t = T) => s.rows.filter(r => r[1] <= t).at(-1)?.[1] ?? 0, watched = s => wt.includes(s.k) || s.rows.some(r => wc.includes(r[0])), show = s => cat === 'all' || (cat === 'watch' ? watched(s) : s.type === cat);

/* ---------- map ---------- */
const cv = $('#cv'), g = cv.getContext('2d'); let WW = 0, HH = 0, proj, path, topo, land, borders, shape = {}, col = {}, z = d3.zoomIdentity, rot = [20, -14], gk = 1, seen = new Map(), tags = [], phase = 0, last = 0, dirty = true, zoom, block = [], later = 0;
function colours() { const p = document.createElement('i'); document.body.append(p); for (const k of ['sea', 'land', 'edge', 'sign', 'signink', 'bg', 'ink', 'now', 'move', 'down']) { p.style.color = `var(--${k})`; col[k] = getComputedStyle(p).color } p.remove(); dirty = true }
function size() {
  const b = $('#stage').getBoundingClientRect(); if (!b.width) return; const q = Math.min(2, devicePixelRatio || 1); WW = b.width; HH = b.height; cv.width = WW * q; cv.height = HH * q; g.setTransform(q, 0, 0, q, 0, 0);
  if (view === 'globe') proj = d3.geoOrthographic().scale(Math.min(WW, HH) / 2 * .94 * gk).translate([WW / 2, HH / 2]).clipAngle(90);
  else { proj = d3.geoNaturalEarth1().fitExtent([[6, 6], [WW - 6, HH - 6]], { type: 'MultiPoint', coordinates: [[-168, 60], [180, 60], [0, 79], [0, -56], [-150, -50], [179, -50]] }); const s = proj.scale(), t = proj.translate(); proj.scale(s * z.k).translate([t[0] * z.k + z.x, t[1] * z.k + z.y]) }
  path = d3.geoPath(proj, g); dirty = true;
  block = $$('.tools>div,.key,#hotb').map(e => e.getBoundingClientRect()).filter(q => q.width).map(q => ({ r: [q.left - b.left, q.top - b.top, q.width, q.height] }))
}
const pt = c => [C[c][1], C[c][2]], vis = p => view !== 'globe' || d3.geoDistance(p, [-rot[0], -rot[1]]) < 1.5, xy = c => vis(pt(c)) ? proj(pt(c)) : null;
function arcPt(a, b, t) { const A = proj(a), B = proj(b); if (view === 'globe') { const p = d3.geoInterpolate(a, b)(t); return [...proj(p), vis(p)] } const x = A[0] + (B[0] - A[0]) * t, y = A[1] + (B[1] - A[1]) * t; return [x, y - Math.sin(Math.PI * t) * Math.min(70, Math.hypot(B[0] - A[0], B[1] - A[1]) * .24), true] }
function arc(a, b, t1, w, c, al) { g.beginPath(); let on = false; for (let i = 0; i <= 24; i++) { const p = arcPt(a, b, t1 * i / 24); if (!p[2]) { on = false; continue } on ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1]); on = true } g.globalAlpha = al; g.lineWidth = w; g.strokeStyle = c; g.lineCap = 'round'; g.stroke(); g.globalAlpha = 1 }
const PL = new Path2D('M11 0C11-1 10-1.700 8.800-1.700H3.400L-2-10.200h-2.300L-1.700-1.700H-6.600L-8.400-4.100h-1.500L-8.700 0l-1.200 4.100h1.500L-6.600 1.700h4.900L-4.300 10.200H-2L3.400 1.700h5.400C10 1.700 11 1 11 0z');
function plane(a, b, t) { const p = arcPt(a, b, t), q = arcPt(a, b, Math.min(1, t + .02)), o = arcPt(a, b, Math.max(0, t - .02)); if (!p[2]) return; g.save(); g.translate(p[0], p[1]); g.rotate(Math.atan2(q[1] - o[1], q[0] - o[0])); g.lineWidth = 3; g.strokeStyle = col.bg; g.stroke(PL); g.fillStyle = col.move; g.fill(PL); g.restore() }
const free = r => r[0] > 2 && r[0] + r[2] < WW - 2 && r[1] > 2 && r[1] + r[3] < HH - 2 && !tags.some(t => r[0] < t.r[0] + t.r[2] + 3 && r[0] + r[2] + 3 > t.r[0] && r[1] < t.r[1] + t.r[3] + 3 && r[1] + r[3] + 3 > t.r[1]);
function tag(p, text, id, c) { g.font = '700 14px Overpass,Heebo,"Noto Sans Arabic",sans-serif'; g.direction = 'ltr'; g.textAlign = 'left'; if (text.length > 30) text = text.slice(0, 29) + '…'; const w = g.measureText(text).width + 14, h = 23; for (const [x, y] of [[p[0] + 9, p[1] - 29], [p[0] - w - 9, p[1] - 29], [p[0] + 9, p[1] + 7], [p[0] - w - 9, p[1] + 7], [p[0] - w / 2, p[1] - 38], [p[0] - w / 2, p[1] + 16]]) { const r = [x, y, w, h]; if (!free(r)) continue; tags.push({ r, id }); g.beginPath(); g.moveTo(p[0], p[1]); g.lineTo(Math.max(x + 4, Math.min(x + w - 4, p[0])), y + (y < p[1] ? h : 0)); g.lineWidth = 1.5; g.strokeStyle = c; g.stroke(); g.beginPath(); g.roundRect(x, y, w, h, 4); g.fillStyle = col.sign; g.fill(); g.fillStyle = col.signink; g.fillText(text, x + 7, y + 16.500); return true } return false }
function fill(c, f, a) { const s = shape[C[c]?.[3]]; if (!s) return; g.globalAlpha = a; g.beginPath(); path(s); g.fillStyle = f; g.fill(); g.globalAlpha = 1 }
/* legs of an idea: each new country is joined to the one before it, in order */
const legs = s => { const o = [], got = []; for (const r of s.rows) { if (r[1] > T || got.includes(r[0])) continue; if (got.length) o.push([got.at(-1), r[0], r[1]]); got.push(r[0]) } return o };
function draw(ts) {
  if (!proj || !land) return; g.clearRect(0, 0, WW, HH); tags = [...block];
  if (view === 'globe') { proj.rotate(rot); g.beginPath(); path({ type: 'Sphere' }); g.fillStyle = col.edge; g.globalAlpha = .45; g.fill(); g.globalAlpha = 1 }
  g.beginPath(); path(land); g.fillStyle = col.land; g.fill();
  const one = by[sel], list = one ? [one] : ctry ? [] : S.filter(s => show(s) && s.t0 <= T && T - lastT(s) <= DAY), lit = [];
  if (ctry) { fill(ctry, col.ink, .8); const p = xy(ctry); if (p) { g.beginPath(); g.arc(p[0], p[1], 13, 0, 7); g.lineWidth = 2.500; g.strokeStyle = col.ink; g.stroke() } }
  for (const s of list) for (const r of s.rows) if (r[1] <= T) { const age = T - r[1], a = one ? .75 : age < DAY ? .85 - .55 * age / DAY : 0; if (a > 0) lit.push([s, r, a]) }
  { const top = {}; for (const l of lit) if (!top[l[1][0]] || l[1][1] >= top[l[1][0]][1][1]) top[l[1][0]] = l; for (const c in top) fill(c, col[top[c][0].type], top[c][2]) }
  g.beginPath(); path(borders); g.lineWidth = .7; g.strokeStyle = col.edge; g.stroke();
  for (const [s, r] of lit) { const p = xy(r[0]); if (!p) continue; const k = s.id + r[0] + r[1], a = seen.has(k) ? ts - seen.get(k) : 1e9; if (s.type !== 'move' && a < 1500 && !still) { g.beginPath(); g.arc(p[0], p[1], 4 + a / 1500 * 34, 0, 7); g.globalAlpha = 1 - a / 1500; g.lineWidth = 3; g.strokeStyle = col[s.type]; g.stroke(); g.globalAlpha = 1 } g.beginPath(); g.arc(p[0], p[1], shape[C[r[0]][3]] ? 3 : 4.5, 0, 7); g.fillStyle = col[s.type]; g.fill(); g.lineWidth = 1.5; g.strokeStyle = col.bg; g.stroke() }
  for (const s of list) if (s.type === 'move') { const L = legs(s).filter(l => one || T - l[2] < DAY); L.forEach(([a, b, t], i) => { const k = s.id + b + t, w = seen.has(k) ? Math.min(1, (ts - seen.get(k)) / 900) : 1, old = one ? 1 : .4 + .6 * (1 - (T - t) / DAY); arc(pt(a), pt(b), still ? 1 : w, one ? 2.2 : 1.8, col.move, old); if (w < 1 && !still) plane(pt(a), pt(b), w) }); const f = L; if (f.length && !playing) { const t = still ? .5 : phase / 2600 % 1, l = f[Math.floor(phase / 2600) % f.length]; if (!seen.size || ts - Math.max(...seen.values(), 0) > 900) plane(pt(l[0]), pt(l[1]), still ? .55 : t) } }
  if (words1 && hot && D.mode === 'live' && !one && !playing && T >= D.end - 60) later = 1; else later = 0;
  if (one) { const u = {}; for (const r of one.rows) if (r[1] <= T && (!u[r[0]] || playing)) u[r[0]] = r; const R = Object.values(u), F = R[0]; R.sort((a, b) => (b === F) - (a === F) || (playing ? b[1] - a[1] : b[2] - a[2])); let n = 0; const max = WW < 500 ? 5 : 14, said = new Set(); for (const r of R) { const p = xy(r[0]); if (p && n < max && !said.has(r[5]) && tag(p, r[5], one.id, col[one.type])) { n++; said.add(r[5]) } } }
  else if (!ctry) for (const s of [...list].sort((a, b) => lastT(b) - lastT(a) || lands(b).length - lands(a).length).slice(0, WW < 500 ? 4 : 9)) { const r = s.rows.filter(r => r[1] <= T && T - r[1] <= DAY).sort((a, b) => b[2] - a[2])[0]; const p = r && xy(r[0]); if (p) tag(p, r[5], s.id, col[s.type]) }
  if (later) { const lim = Math.max(5, WW * HH / 21000); let n = 0; g.font = '600 13px Overpass,Heebo,"Noto Sans Arabic",sans-serif'; g.direction = 'ltr'; g.textAlign = 'left'; const on = new Set(lit.map(l => l[1][0])); for (const [c, w] of tops()) { if (n >= lim) break; if (on.has(c)) continue; const p = xy(c); if (!p || p[0] < 0 || p[0] > WW || p[1] < 0 || p[1] > HH) continue; const x = w.length > 24 ? w.slice(0, 23) + '…' : w, m = g.measureText(x).width, q = [p[0] - m / 2 - 3, p[1] - 9, m + 6, 18]; if (!free(q)) continue; n++; tags.push({ r: q, c }); g.lineWidth = 3.500; g.lineJoin = 'round'; g.strokeStyle = col.land; g.strokeText(x, q[0] + 3, q[1] + 13.500); g.fillStyle = col.ink; g.globalAlpha = c === ctry ? 1 : .82; g.fillText(x, q[0] + 3, q[1] + 13.500); g.globalAlpha = 1 } }
}
const tops = () => Object.entries(hot.c).filter(([c, a]) => C[c] && a.length).map(([c, a]) => { const f = a.filter(x => hot.end - x[1] < 6 * H), b = (f.length ? f : a).reduce((m, x) => x[2] > m[2] ? x : m); return [c, b[0], b[2]] }).sort((a, b) => b[2] - a[2])
const moving = ts => playing || ts - Math.max(0, ...seen.values()) < 1600 || (!still && S.some(s => s.type === 'move' && (s.id === sel || (!sel && !ctry && s.t0 <= T && T - lastT(s) <= DAY))));
function tick(ts) {
  const dt = Math.min(60, ts - last); if (page === 'map' && document.visibilityState === 'visible' && dt > 14) { last = ts; phase += dt;
    if (playing) { const T0 = T; T = Math.min(stop, T + dt * speed); for (const s of S) if (!sel || s.id === sel) for (const r of s.rows) if (r[1] > T0 && r[1] <= T) seen.set(s.id + r[0] + r[1], ts); if (T >= stop) { playing = false; ctl() } bar(); feed(); if (sel) said() }
    if (dirty || moving(ts)) { draw(ts); dirty = false } } requestAnimationFrame(tick)
}
function fit(rs) { if (view === 'globe') { let x = 0, y = 0, w = 0; for (const r of rs) { const p = pt(r[0]), a = p[1] * Math.PI / 180, o = p[0] * Math.PI / 180; x += Math.cos(a) * Math.cos(o); y += Math.cos(a) * Math.sin(o); w += Math.sin(a) } rot = [-Math.atan2(y, x) * 180 / Math.PI, -Math.atan2(w, Math.hypot(x, y)) * 180 / Math.PI * .7]; dirty = true; return }
  let t = d3.zoomIdentity; if (rs.length) { const z0 = z; z = d3.zoomIdentity; size(); const P = rs.map(r => proj(pt(r[0]))), x0 = Math.min(...P.map(p => p[0])), x1 = Math.max(...P.map(p => p[0])), y0 = Math.min(...P.map(p => p[1])), y1 = Math.max(...P.map(p => p[1])), k = Math.max(1, Math.min(4, .62 * Math.min(WW / (x1 - x0 + 1), HH / (y1 - y0 + 1)))); z = z0; size(); if (k > 1.15) t = d3.zoomIdentity.translate(Math.min(0, Math.max(WW * (1 - k), WW / 2 - k * (x0 + x1) / 2)), Math.min(0, Math.max(HH * (1 - k), HH / 2 - k * (y0 + y1) / 2))).scale(k) }
  const s = d3.select(cv); still ? s.call(zoom.transform, t) : s.transition().duration(550).call(zoom.transform, t) }
const hit = e => { const b = cv.getBoundingClientRect(), x = e.clientX - b.left, y = e.clientY - b.top, t = tags.find(t => (t.id || t.c) && x > t.r[0] && x < t.r[0] + t.r[2] && y > t.r[1] && y < t.r[1] + t.r[3]); if (t) return t.id ? { s: t.id } : { c: t.c }; const q = proj.invert?.([x, y]); if (!q || (view === 'globe' && Math.hypot(x - WW / 2, y - HH / 2) > proj.scale())) return; let n = null, m = 14; for (const c in C) if (!shape[C[c][3]]) { const p = xy(c), d = p ? Math.hypot(p[0] - x, p[1] - y) : 99; if (d < m) { m = d; n = c } } return { c: n || Object.keys(C).find(c => shape[C[c][3]] && d3.geoContains(shape[C[c][3]], q)) } };
{ let p0; cv.addEventListener('pointerdown', e => p0 = [e.clientX, e.clientY, ...rot]); addEventListener('pointermove', e => { if (p0 && view === 'globe' && e.buttons) { rot = [p0[2] + (e.clientX - p0[0]) * .3 / gk, Math.max(-70, Math.min(70, p0[3] - (e.clientY - p0[1]) * .3 / gk))]; dirty = true } else if (e.target === cv && !e.buttons) { const h = hit(e); cv.style.cursor = h?.s || h?.c ? 'pointer' : '' } });
  cv.addEventListener('click', e => { if (p0 && Math.hypot(e.clientX - p0[0], e.clientY - p0[1]) > 5) return; const h = hit(e); if (h?.s && h.s !== sel) pick(h.s); else if (h?.c) { const s = !sel && S.filter(s => show(s) && s.rows.some(r => r[0] === h.c && r[1] <= T && T - r[1] <= DAY)); s?.length === 1 ? pick(s[0].id) : country(h.c) } }) }

/* ---------- list ---------- */
const place = s => { const n = lands(s).length; return n < 2 ? nm(s.rows[0][0]) + ', ' + full(s.rows[0][1]) : t('since', { p: cn(n), t: full(s.rows[0][1]) }) };
const row = s => `<button class="row" data-s="${s.id}" aria-pressed="${sel === s.id}"><i class="dot ${s.type}"></i><span><b>${esc(title(s))}</b><small>${esc(place(s))}</small><small class="v ${s.verdict}">${esc(t('v_' + s.verdict))}</small></span></button>`;
function feed(force) {
  const A = S.filter(s => s.t0 <= T), key = [cat, sel, utc, lang, wc, wt, A.map(s => s.id + lands(s).length + (T - lastT(s) <= DAY)).join()].join('|'); if (!force && key === sig) return; sig = key;
  const ok = A.filter(show), now = ok.filter(s => T - lastT(s) <= DAY).sort((a, b) => lands(b).length - lands(a).length || lastT(b) - lastT(a)), old = ok.filter(s => T - lastT(s) > DAY).sort((a, b) => lastT(b) - lastT(a));
  $('#sum').textContent = D.total ? t('sum', { n: num(D.total), c: num(D.countries), s: num(A.length) }) : '';
  $('#cats').innerHTML = [['all', t('all')], ...KINDS.map(k => [k, t(k)]), ...(wc.length + wt.length || cat === 'watch' ? [['watch', t('wl')]] : [])].map(([k, l]) => `<button data-cat="${k}" aria-pressed="${cat === k}">${esc(l)}</button>`).join('');
  $('#rows').innerHTML = (now.length ? `<h2 class="grp">${esc(t('h24'))}</h2>${now.map(row).join('')}` : `<p class="grp" style="font-weight:400">${esc(t(cat === 'watch' ? 'quietw' : 'quiet'))}</p>`) + (old.length ? `<h2 class="grp">${esc(t('old'))}</h2>${old.map(row).join('')}` : '')
}

/* ---------- details ---------- */
const bidi = x => esc(x).replace(/([“«]\s?|&quot;)(.+?)(\s?[”»]|&quot;)/g, '$1<bdi>$2</bdi>$3');
const topic = k => L.u['t_' + k] || t('t_down');
const rare = r => r[3] == null ? '' : r[3] === 0 ? (r[4] ? t('r_since', { m: fmt({ month: 'long', year: 'numeric', timeZone: 'UTC' }).format(new Date(r[4])) }) : t('r_never')) : r[3] === 1 ? t('r_once') : r[3] === 2 ? t('r_twice') : t('r_n', { n: num(r[3]) });
function said() { const s = by[sel], R = s.rows.filter(r => r[1] <= T), n = all ? 99 : 7, el = $('#said'); if (!el || +el.dataset.n === R.length + (all ? 1000 : 0)) return; el.dataset.n = R.length + (all ? 1000 : 0); el.innerHTML = R.slice(0, n).map((r, i) => `<li><div class="l"><button class="lk" style="padding:0;min-height:0" data-c="${r[0]}">${esc(nm(r[0]))}</button><span dir="${i ? 'ltr' : 'auto'}">${i ? gap(r[1] - R[0][1]) : full(r[1])}</span></div><span class="tag" dir="auto">${esc(r[5])}</span><small>${esc(t('vol', { v: vol(r[2]) }))}${rare(r) ? '. ' + esc(rare(r)) : ''}</small></li>`).join(''); $('#more').hidden = R.length <= n; $('#more').textContent = t('more', { n: num(R.length) }) }
function card(keep) {
  const el = $('#card'), s = by[sel]; el.hidden = !s && !ctry; $('#map').classList.toggle('open', !el.hidden); if (el.hidden) return; const top = keep ? el.scrollTop : 0, X = `<button class="x" id="close" aria-label="${esc(t('close'))}">×</button>`;
  if (s) { const q = encodeURIComponent(s.rows[0][5] + ' ' + new Date(s.t0 * 1000).toLocaleDateString('en-GB', { day: 'numeric', month: 'long', year: 'numeric', timeZone: 'UTC' })), on = wt.includes(s.k), note = txt('n', s.id, s.note), why = txt('w', s.id, s.why);
    el.innerHTML = `${X}<div><p class="kind"><i class="dot ${s.type}"></i>${esc(t(s.type))}</p><h2>${esc(title(s))}</h2>
    <div class="ver"><b>${esc(t('l_' + s.verdict))}</b><p>${esc(s.verdict === 'open' ? t('x_open') : s.verdict === 'news' ? t('x_news') : note)}</p><p class="src">${s.src.length ? s.src.slice(0, 4).map(a => `<a href="${safe(a[1])}" target="_blank" rel="noopener" dir="auto">${esc(a[0])}</a>`).join('') : `<a href="https://www.google.com/search?q=${q}" target="_blank" rel="noopener">${esc(t('find'))}</a>`}</p></div>
    <div class="act">${s.rows.length > 1 ? `<button class="btn" id="one">${esc(t('again'))}</button>` : ''}<button class="btn g" data-wt="${s.k}" aria-pressed="${on}">${esc(t(on ? 'watching' : 'watch', { x: topic(s.k) }))}</button></div>
    ${why ? `<h3>${esc(t('why'))}</h3><p>${esc(why)}</p>` : ''}
    ${s.grow.length ? `<h3>${esc(t('grew'))}</h3><ol class="grow">${s.grow.map((a, i) => { const x = L.r?.g?.[i] || a[2]; return `<li><time>${day(a[0])}${a[1] === 's' ? '<br>' + clock(a[0]) : ''}</time><span class="${a[1] === 's' ? 's' : ''}">${a[3] ? `<a href="${safe(a[3])}" target="_blank" rel="noopener">${bidi(x)}</a>` : bidi(x)}</span></li>` }).join('')}</ol><p class="sm" style="margin-top:6px">${esc(t('bold'))}</p>` : ''}
    <h3>${esc(t('typed'))}</h3><ol class="said" id="said"></ol><button class="lk" id="more" hidden></button></div>`; if (!keep) all = false; said(); el.scrollTop = top; return }
  const c = ctry, on = wc.includes(c), mine = S.filter(s => s.rows.some(r => r[0] === c && r[1] <= T)), F = Object.entries(D.usual).map(([k, v]) => [topic(k), v[c] || 0]), mx = Math.max(12, ...F.map(f => f[1]));
  el.innerHTML = `${X}<div><p class="kind">${esc(t('country'))}</p><h2>${esc(nm(c))}</h2><div class="act"><button class="btn g" data-wc="${c}" aria-pressed="${on}">${esc(t(on ? 'watching' : 'watch', { x: nm(c) }))}</button></div>${on ? `<p class="sm" style="margin-top:8px">${esc(t('saved'))}</p>` : ''}
  ${hot?.c[c]?.length && D.mode === 'live' ? `<h3>${esc(t('trend'))}</h3>${hot.r?.[c] ? `<p class="sm">${esc(t('upd', { a: ago(Date.now() / 1000 - hot.r[c]) }))}</p>` : ''}<ol class="said">${hot.c[c].map(x => `<li><div class="l"><b dir="auto">${esc(x[0])}</b><span>${esc(ago(Date.now() / 1000 - x[1]))}</span></div><small>${esc(t('vol', { v: vol(x[2]) }))}${x[4] ? `. <a href="${safe(x[4])}" target="_blank" rel="noopener" dir="auto">${esc(x[3])}</a>` : ''}</small></li>`).join('')}</ol>` : ''}
  <h3>${esc(t('here'))}</h3>${mine.length ? `<div style="margin:0 -18px">${mine.sort((a, b) => b.t0 - a.t0).map(row).join('')}</div>` : `<p>${esc(t('none', { t: full(T) }))}</p>`}
  <h3>${esc(t('often'))}</h3><p class="sm">${esc(t('spells'))}</p><ul class="freq">${F.map(([k, n]) => `<li><div><span>${esc(k[0].toUpperCase() + k.slice(1))}</span><b>${n < 2 ? esc(t('rarely')) : num(n)}</b></div><i style="width:${n / mx * 100}%"></i></li>`).join('')}</ul>
  ${D.partial.includes(c) ? `<p class="sm" style="margin-top:16px">${esc(t('partial', { c: nm(c) }))}</p>` : ''}</div>`; el.scrollTop = top
}
function pick(id) { const s = by[id]; go('map'); if (!s) { sel = ctry = null; card(); $('#ctry').value = ''; feed(1); reflow([]); return } playing = false; ctry = null; $('#ctry').value = ''; sel = id; T = Math.max(T, s.t1); if (T > s.t1 + DAY) T = s.t1; card(); feed(1); ctl(); bar(); reflow(s.rows); $(`#rows [data-s="${id}"]`)?.scrollIntoView({ block: 'nearest' }) }
function country(c) { if (!C[c]) return; go('map'); sel = null; ctry = c; playing = false; $('#ctry').value = c; card(); feed(1); ctl(); reflow([[c]]) }
function reflow(rs) { size(); fit(rs.length === 1 && WW > 600 ? [] : rs); draw(performance.now()) }

/* ---------- time ---------- */
const IC = { p: '<svg viewBox="0 0 18 18" aria-hidden="true"><path fill="currentColor" d="M4 2l12 7-12 7z"/></svg>', s: '<svg viewBox="0 0 18 18" aria-hidden="true"><path fill="currentColor" d="M3 2h4v14H3zM11 2h4v14h-4z"/></svg>' };
function ctl() { $('#pp').innerHTML = playing ? IC.s : IC.p; $('#pp').ariaLabel = t(playing ? 'pause' : 'play'); const o = $('#one'); if (o) o.textContent = t(playing ? 'pause' : 'again') }
function bar() { const f = (T - D.start) / (D.end - D.start); $('#sl').value = f * 1000; $('#tt').textContent = full(T); $('#sl').setAttribute('aria-valuetext', full(T)); const h = $('#ph'); if (h) h.setAttribute('x', f * 1000 - 1) }
function lanes() {
  const L = [], X = t => (t - D.start) / (D.end - D.start) * 1000, n = 6; let h = '';
  for (const s of [...S].sort((a, b) => a.t0 - b.t0)) { const x = X(s.t0), w = Math.max(9, X(s.t1) - x); let i = 0; while (i < n - 1 && L[i] > x - 3) i++; L[i] = x + w; h += `<rect class="b" data-s="${s.id}" x="${Math.min(x, 991)}" y="${i * 7}" width="${w}" height="5" rx="1.500" fill="var(--${s.type})" opacity="${show(s) ? 1 : .2}"><title>${esc(title(s))}</title></rect>` }
  $('#lanes').setAttribute('viewBox', '0 0 1000 42'); $('#lanes').innerHTML = h + '<rect id="ph" y="-2" width="2" height="46" fill="var(--ink)"/>';
  const d = (D.end - D.start) / DAY, step = Math.max(1, Math.ceil(d / Math.max(2, Math.min(7, Math.floor($('#lanes').getBoundingClientRect().width / (lang === 'ar' ? 105 : 85)))))); let m = Math.ceil(D.start / DAY) * DAY, o = ''; for (; m <= D.end - DAY * d * .03; m += step * DAY) { const x = (m - D.start) / (D.end - D.start) * 100; o += `<span dir="auto" style="${x > 88 ? 'right:0' : `left:${x}%`}">${day(m + H * 12)}</span>` } $('#days').innerHTML = o
}
const play = (a, b, ms) => { T = a; stop = b; speed = (b - a) / ms; seen.clear(); playing = true; ctl(); $('#said')?.removeAttribute('data-n') };
const setT = t => { playing = false; T = t; seen.clear(); ctl(); bar(); feed(); if (sel && by[sel].t0 > T) { sel = null; card(); size() } else if (sel) said(); else if (ctry) card(1); dirty = true };

/* ---------- shell ---------- */
function go(p) { page = p; for (const e of $$('[data-page]')) e.hidden = e.dataset.page !== p; for (const b of $$('nav button')) b.dataset.p === p ? b.setAttribute('aria-current', 'page') : b.removeAttribute('aria-current'); if (p === 'map') { size(); dirty = true } }
const views = () => { $$('#view button').forEach(b => b.setAttribute('aria-pressed', b.dataset.v === view)) };
const TEST = [['e1', '2026-11-03', '09:13', '09:10', ['CO']], ['e2', '2026-11-12', '17:46', '17:50', ['US']], ['e3', '2025-10-20', '07:11', '07:00', ['PH']], ['e4', '2025-04-28', '10:33', '10:30', ['ES', 'PT']], ['e5', '2025-03-28', '06:20', '06:20', ['TH', 'MY', 'MM']]];
function words() {
  document.documentElement.lang = lang; document.documentElement.dir = ['he', 'ar'].includes(lang) ? 'rtl' : 'ltr';
  for (const e of $$('[data-i]')) e.textContent = t(e.dataset.i); for (const e of $$('[data-l]')) e.ariaLabel = t(e.dataset.l);
  const lv = D.mode === 'live'; $('#l1h').textContent = t(lv ? 'n1h' : 'n1rh'); $('#l1').textContent = t(lv ? 'n1' : 'n1r');
  $('#from').innerHTML = esc(L.u.n6 || '').replace('{a}', '<a href="https://huggingface.co/datasets/aurman/GoogleTrendArchive" target="_blank" rel="noopener" dir="ltr">GoogleTrendArchive</a>');
  $('#ctry').innerHTML = `<option value="">${esc(t('look'))}</option>` + Object.keys(C).map(c => [c, nm(c)]).sort((a, b) => a[1].localeCompare(b[1], loc())).map(([c, n]) => `<option value="${c}">${esc(n)}</option>`).join(''); $('#ctry').value = ctry || '';
  $('#tests').innerHTML = TEST.map(r => `<tr><td>${esc(t(r[0]))}<br><span class="sm" style="font-weight:400">${esc(fmt({ day: 'numeric', month: 'short', year: 'numeric', timeZone: 'UTC' }).format(new Date(r[1])))}</span></td><td>${r[2]}</td><td>${r[3]}</td><td>${esc(new Intl.ListFormat(loc()).format(r[4].map(nm)))}</td></tr>`).join('')
}
async function speak(l) {
  if (!LANGS[l]) l = 'en'; try { const r = await fetch(`lang/${l}.json${V}`); if (!r.ok) throw 0; L = await r.json(); lang = l } catch { if (l !== 'en' && !L.u.map) return speak('en'); return }
  if (FONT[l] && !$('#f-' + l)) document.head.insertAdjacentHTML('beforeend', `<link id="f-${l}" rel="stylesheet" href="https://fonts.googleapis.com/css2?family=${FONT[l]}:wght@400;600;700;800&display=swap">`);
  $('#lang').value = lang; if (D) { words(); paint() }
}
const paint = () => { zone(); src(); feed(1); lanes(); ctl(); bar(); card(1); mode(); dirty = true };
/* when was this last updated */
function mode() {
  const lv = D.mode === 'live', s = lv ? Date.now() / 1000 - D.end : 0, late = s > 20 * 60; $('#mode').className = 'mode' + (lv ? late ? ' late' : ' live' : '');
  $('#ms').innerHTML = lv ? `${esc(t('live'))}<em>${esc(t('upd', { a: ago(s) }))}</em><u>${clock(D.end)}</u>` : `${esc(t('replay'))}<em>${esc(t('nov'))}</em>`;
  $('#stamp').innerHTML = lv ? `<b>${esc(t('last', { t: full(D.end) }))}</b><br>${esc(late ? t('late') : t('next', { t: clock(D.end + Math.ceil((s + 1) / 300) * 300) }))}` : LIVE ? '' : `<a href="${HOME}" target="_blank" rel="noopener">${esc(t('golive'))}</a>`; $('#stamp').hidden = !lv && !!LIVE
}
const src = () => { const h = $('#hotb'); h.hidden = !(hot && D.mode === 'live'); h.setAttribute('aria-pressed', words1); $('#src').hidden = !fresh; $('#src').innerHTML = [['live', t('live')], ['replay', t('nov')]].map(([k, l]) => `<button data-src="${k}" aria-pressed="${D.mode === k}">${esc(l)}</button>`).join('') };
const take = () => { S = D.signals.filter(s => s.rows.length && s.rows.every(r => C[r[0]])); by = {}; S.forEach(s => { s.t0 = s.rows[0][1]; s.t1 = s.rows.at(-1)[1]; s.src ||= []; s.grow ||= []; by[s.id] = s }) };
function swap(m) { D = m === 'live' ? { ...replay, ...fresh } : replay; playing = false; sel = ctry = null; take(); T = D.end; seen.clear(); words(); paint(); size(); fit([]) }
const tog = (a, v) => a.includes(v) ? a.filter(x => x !== v) : [...a, v];
document.addEventListener('click', e => {
  const b = e.target.closest('button,rect.b'); if (!b) return; const d = b.dataset;
  if (d.p) go(d.p); else if (b.id === 'home') pick(null); else if (d.cat) { cat = d.cat; feed(1); lanes(); bar(); if (sel || ctry) pick(null); dirty = true } else if (d.s) pick(d.s); else if (d.c) country(d.c); else if (b.id === 'close') { pick(null) }
  else if (b.id === 'hotb') { words1 = !words1; ls.set('hot', words1); src(); dirty = true } else if (d.v) { view = d.v; ls.set('view', view); views(); size(); if (sel) fit(by[sel].rows); dirty = true } else if (d.z) { if (view === 'globe') { gk = Math.max(1, Math.min(4, gk * d.z)); size() } else d3.select(cv).transition().duration(still ? 0 : 250).call(zoom.scaleBy, +d.z) }
  else if (b.id === 'pp') { if (playing) { playing = false; ctl(); dirty = true } else { if (sel || ctry) pick(null); play(T >= D.end - 60 ? D.start : T, D.end, 52000 * (D.end - (T >= D.end - 60 ? D.start : T)) / (D.end - D.start)) } }
  else if (b.id === 'one') { if (playing) { playing = false; ctl() } else { const s = by[sel]; play(s.t0 - 600, s.t1 + 60, still ? 50 : Math.min(12000, 2500 + 500 * s.rows.length)) } } else if (b.id === 'more') { all = true; said() }
  else if (b.id === 'tz') { utc = !utc; ls.set('utc', utc); zone(); feed(1); lanes(); bar(); card(1); mode() } else if (d.src) swap(d.src); else if (d.wt) { wt = tog(wt, d.wt); ls.set('wt', wt); card(1); feed(1); $(`[data-wt="${d.wt}"]`)?.focus() } else if (d.wc) { wc = tog(wc, d.wc); ls.set('wc', wc); card(1); feed(1); $(`[data-wc="${d.wc}"]`)?.focus() }
});
const zone = () => { $('#tz').textContent = t(utc ? 'utc' : 'mine') };
$('#sl').addEventListener('input', e => setT(D.start + (D.end - D.start) * e.target.value / 1000)); $('#lang').addEventListener('change', e => { ls.set('lang', e.target.value); speak(e.target.value) }); $('#ctry').addEventListener('change', e => e.target.value ? country(e.target.value) : pick(null)); addEventListener('keydown', e => { if (e.key === 'Escape' && (sel || ctry) && page === 'map') pick(null) });
/* the same files sit under ten folders: one per minute, so that the host's five-minute cache never serves an old copy */
const get = async u => { const r = await fetch(u.replace('{m}', Math.floor(Date.now() / 6e4) % 10), { cache: 'no-store' }); if (!r.ok) throw r.status; return r.json() }, pull = async () => { const n = await get(LIVE); if (!n.signals) throw 0; if (n.end !== hot?.end) await get(LIVE.replace('live.json', 'now.json')).then(h => { if (h.c) hot = h }).catch(() => { }); return n };
(async () => {
  const J = u => fetch(u).then(r => { if (!r.ok) throw r.status; return r.json() });
  $('#lang').innerHTML = Object.entries(LANGS).map(([k, v]) => `<option value="${k}" lang="${k}">${v}</option>`).join('');
  const want = new URLSearchParams(location.search).get('lang') || ls.get('lang', null) || (navigator.languages || []).map(l => l.slice(0, 2).replace('iw', 'he')).find(l => LANGS[l]) || 'en';
  try { [replay, topo] = await Promise.all([J('data/replay.json' + V), J('data/world.json'), speak(want)]) } catch { $('#sum').textContent = t('fail') === 'fail' ? 'The map data did not load. Reload the page to try again.' : t('fail'); return }
  D = replay; if (LIVE) try { fresh = await pull(); D = { ...replay, ...fresh } } catch { }
  C = D.c; take(); T = D.end;
  const o = topo.objects.countries, ids = new Set(Object.values(C).map(c => c[3])); land = topojson.merge(topo, o.geometries.filter(x => x.id !== '010')); borders = topojson.mesh(topo, o, (a, b) => a !== b); for (const f of topojson.feature(topo, o).features) if (ids.has(f.id)) shape[f.id] = f;
  zoom = d3.zoom().scaleExtent([1, 8]).filter(e => view === 'flat' && (e.type.startsWith('touch') ? e.touches.length > 1 : !e.button)).on('zoom', e => { z = e.transform; size() }); const ext = () => zoom.extent([[0, 0], [WW, HH]]).translateExtent([[0, 0], [WW, HH]]);
  colours(); views(); words(); size(); ext(); d3.select(cv).call(zoom).on('dblclick.zoom', null); paint();
  new ResizeObserver(() => { size(); ext(); draw(performance.now()) }).observe($('#stage')); new ResizeObserver(() => { lanes(); bar() }).observe($('#time')); matchMedia('(prefers-color-scheme:dark)').addEventListener('change', colours); new MutationObserver(colours).observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme', 'class', 'style'] });
  document.fonts?.ready.then(() => dirty = true); const h = window.claude?.hot; if (h?.data?.sel) pick(h.data.sel); h?.snapshot?.(() => ({ sel })); requestAnimationFrame(t => { last = t; tick(t) });
  setInterval(mode, 15e3);
  if (LIVE) { const more = async () => { if (document.visibilityState !== 'visible' || (fresh && Date.now() / 1000 - fresh.end < 280)) return; try { const n = await pull(); if (fresh && n.end <= fresh.end) return; const first = !fresh; fresh = n; if (first) return swap('live'); if (D.mode !== 'live' || playing) return src(); const at = T >= D.end - 60; D = { ...replay, ...fresh }; take(); if (at) T = D.end; if (sel && !by[sel]) pick(null); paint() } catch { } }; setInterval(more, 6e4); document.addEventListener('visibilitychange', more) }
})();
}
