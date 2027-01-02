{
const E = window.ECO, $ = id => document.getElementById(id), N = E.households.info.length, M = E.months;
const LEVER = Object.fromEntries(E.levers.map(v => [v.param, v])), METRICS = E.metrics, MISSED = METRICS.findIndex(m => m.key === 'missed_households'), JOBS = METRICS.findIndex(m => m.key === 'unemployment');
const MAIN = E.metrics.flatMap((m, i) => m.main ? [i] : []).sort((a, b) => METRICS[a].main - METRICS[b].main), DETAIL = window.ECO_DETAIL ??= {};
const make = (tag, props = {}, ...kids) => { const e = Object.assign(document.createElement(tag), props); e.append(...kids); return e; };
const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c]);
const sign = (x, d = 1) => { const v = Math.abs(x).toFixed(d); return (+v === 0 ? '' : x > 0 ? '+' : '−') + v; };
const rupee = x => '₹' + Math.round(x).toLocaleString('en-IN');
const unitOf = i => ({ percent: '%', points: ' points' })[METRICS[i].kind] ?? ' ' + (METRICS[i].unit || '');
const digits = i => METRICS[i].kind === 'percent' ? 1 : 2;
const change = (x, i) => sign(x, digits(i)) + unitOf(i);

// ---------------------------------------------------------------- the scenario being built
let state = {};                                                       // lever -> position in its list of values
let year = 1, month = 17, chosen = -1, metric = MISSED, timer = 0, view = 'people', saved = [], ticket = 0;
const calmAt = v => v.values.indexOf(v.default);
const moved = s => Object.keys(s).filter(p => s[p] !== calmAt(LEVER[p]));
const fromSet = set => Object.fromEntries(Object.entries(set).map(([p, x]) => [p, LEVER[p].values.indexOf(x)]));
const same = (a, b) => { const p = moved(a), q = moved(b); return p.length === q.length && p.every(k => a[k] === b[k]); };
const SCENES = E.scenarios.map(s => ({ ...s, state: fromSet(s.set) }));
function show(v, i) {
  const x = v.values[i], n = v.names?.[Number.isInteger(x) ? x.toFixed(1) : String(x)] ?? v.names?.[String(x)];
  if (n) return n; if (typeof x === 'boolean') return x ? 'On' : 'Off';
  const t = (x * v.scale).toLocaleString('en-IN', { minimumFractionDigits: v.digits, maximumFractionDigits: v.digits }).replace('-', '−'), u = v.unit || '';
  return u.startsWith('%') ? t + u : u.startsWith('₹') ? '₹' + t + u.slice(1) : u.startsWith('Rs') ? '₹' + t + u.slice(2) : u ? t + ' ' + u : t;
}
const brief = (v, i) => show(v, i).replace(/^([^ ]+) .*/, (all, a) => /^(No|On|Off)$/.test(a) ? all : a);

/** What a scenario does. A run of the model when there is one, otherwise separate effects added up. */
function result(s) {
  const on = moved(s), n = E.kinds.length;
  if (!on.length) return { how: 'none', mean: Array(n).fill(0), error: Array(n).fill(0), groups: Array(10).fill(0), parts: [], on, failures: 0 };
  const parts = on.map(p => ({ p, v: LEVER[p], i: s[p], r: now(LEVER[p].runs[s[p]]) })), k = SCENES.findIndex(x => same(x.state, s));
  if (k >= 0) return { how: 'model', scene: k, ...now(E.scenarios[k].run), parts, on };
  if (on.length === 1 && !Object.keys(parts[0].v.needs).length) return { how: 'model', ...parts[0].r, parts, on };
  // a lever that needs another was run together with it, so those two together are a model run as well
  const lead = parts.find(q => { const need = fromSet(q.v.needs); return on.length === Object.keys(need).length + 1 && Object.keys(need).length === 1 && Object.keys(need).every(p => need[p] === s[p]); });
  const add = f => parts[0].r[f].map((_, j) => parts.reduce((t, q) => t + q.r[f][j], 0));
  const mean = add('mean').map((x, j) => E.kinds[j] === 'percent' ? Math.max(x, -100) : x);
  const chance = parts[0].r.mean.map((_, j) => Math.hypot(...parts.map(q => q.r.error[j])));
  const size = parts[0].r.mean.map((_, j) => parts.reduce((t, q) => t + Math.abs(q.r.mean[j]) + q.r.error[j], 0));
  return { how: lead ? 'model' : 'estimate', lead: lead?.p, mean, error: chance.map((x, j) => lead ? x : x + (E.mixes.share[year][j] ?? .3) * size[j]), groups: add('groups'), parts, on, failures: Math.max(0, parts.reduce((t, q) => t + q.r.failures - E.failures_calm, E.failures_calm)) };
}
const now = r => ({ mean: r.mean[year], error: r.error[year], groups: r.groups[year], failures: r.failures });   // for the chosen year

// monthly detail sits in one small file per lever, loaded when first needed
const loading = {};
const load = name => DETAIL[name] ? Promise.resolve() : loading[name] ??= new Promise((done, fail) => { const s = make('script', { src: `data/${encodeURIComponent(name)}.js`, onload: done, onerror: () => { delete loading[name]; fail(new Error(name)); } }); document.head.append(s); });
const wants = r => r.scene !== undefined ? ['_scenarios'] : [...new Set(r.parts.flatMap(q => [q.p, ...Object.keys(q.v.needs)]))];
function series(r, i) {
  if (r.how === 'none') return { v: Array(M).fill(0), e: Array(M).fill(0) };
  if (r.scene !== undefined) { const d = DETAIL._scenarios[r.scene]; return { v: d.effect[i], e: d.error[i] }; }
  const d = r.parts.map(q => DETAIL[q.p][q.i]), v = d[0].effect[i].map((_, m) => d.reduce((t, x) => t + x.effect[i][m], 0));
  const e = v.map((_, m) => { const c = Math.hypot(...d.map(x => x.error[i][m])); return r.how === 'model' ? c : c + (E.mixes.share[Math.min(Math.floor(m / 12), E.mixes.share.length - 1)][i] ?? .3) * d.reduce((t, x) => t + Math.abs(x.effect[i][m]) + x.error[i][m], 0); });
  return { v: METRICS[i].kind === 'percent' ? v.map(x => Math.max(x, -100)) : v, e };
}

// ---------------------------------------------------------------- households on the map
const cache = new Map();
function people(text) {                                               // bits: behind for every month and household, then out of work
  if (!cache.has(text)) { const b = atob(text), out = new Uint8Array(2 * M * N); for (let k = 0; k < out.length; k++) out[k] = b.charCodeAt(k >> 3) >> (7 - (k & 7)) & 1; cache.set(text, out); }
  return cache.get(text);
}
const calmPeople = people(E.households.calm); let nowPeople = calmPeople;
function mapFor(r) {
  if (r.how === 'none') return calmPeople;
  if (r.scene !== undefined) return people(DETAIL._scenarios[r.scene].people);
  if (r.lead || r.parts.length === 1) return people(DETAIL[r.lead ?? r.parts[0].p][state[r.lead ?? r.parts[0].p]].people);
  const sum = Int8Array.from(calmPeople);
  for (const q of r.parts) {
    const a = people(DETAIL[q.p][q.i].people), need = Object.entries(fromSet(q.v.needs)), b = need.length === 1 ? people(DETAIL[need[0][0]][need[0][1]].people) : calmPeople;
    for (let k = 0; k < sum.length; k++) sum[k] += a[k] - b[k];
  }
  return Uint8Array.from(sum, x => x > 0 ? 1 : 0);
}
const behind = (P, m, i) => P[m * N + i], jobless = (P, m, i) => P[(M + m) * N + i];

const probe = document.body.appendChild(make('i', { hidden: true }));
const col = v => { probe.style.color = `var(${v})`; return getComputedStyle(probe).color; };
const cv = $('map'), cx = cv.getContext('2d'); let pos = [], hubs = [], W = 0, HT = 0, dot = 4;
const members = Array.from({ length: 1 + Math.max(...E.households.info.map(h => h.bank)) }, () => []);
E.households.info.forEach((h, i) => members[h.bank].push(i));
function layout() {
  const d = devicePixelRatio || 1; if (!cv.clientWidth) return; W = cv.clientWidth; HT = cv.clientHeight; cv.width = W * d; cv.height = HT * d; cx.setTransform(d, 0, 0, d, 0, 0);
  const order = members.map((m, b) => [b, m.length]).filter(x => x[1]).sort((a, b) => b[1] - a[1]);
  for (let s = Math.sqrt(W * HT / N) * .62; s > 2; s *= .96) {          // largest spacing that fits
    const put = [{ x: W / 2, y: HT / 2, r: 30, b: -1 }]; let fits = true;
    for (const [b, n] of order) {
      const r = s * Math.sqrt(n + 2) * .6 + 11; let best = null;
      for (let k = 0; k < 2600 && !best; k++) {
        const a = k * 2.39996, q = Math.sqrt(k / 2600), x = W / 2 + Math.cos(a) * q * (W / 2 - r), y = HT / 2 + Math.sin(a) * q * (HT / 2 - r);
        if (x > r && x < W - r && y > r && y < HT - r && put.every(p => Math.hypot(p.x - x, p.y - y) > p.r + r)) best = { x, y, r, b };
      }
      if (!best) { fits = false; break; } put.push(best);
    }
    if (!fits) continue;
    hubs = put; dot = Math.min(s * .36, 6.5); pos = [];
    for (const p of put.slice(1)) members[p.b].forEach((i, k) => { const a = k * 2.39996, q = s * .6 * Math.sqrt(k + 2); pos[i] = [p.x + Math.cos(a) * q, p.y + Math.sin(a) * q]; });
    return;
  }
}
function drawMap() {
  if (view !== 'people' || !hubs.length) return;
  const ink = col('--heroink'), base = col('--dot'), hit = col('--hit'), paper = col('--paper'), hero = col('--hero'); let a = 0, b = 0, c = 0;
  cx.clearRect(0, 0, W, HT); cx.strokeStyle = ink; cx.globalAlpha = .4; cx.lineWidth = 1.5;
  for (const h of hubs.slice(1)) { cx.beginPath(); cx.moveTo(hubs[0].x, hubs[0].y); cx.lineTo(h.x, h.y); cx.stroke(); }
  cx.globalAlpha = 1;
  const late = [], disc = (i, r, fill, line) => { cx.beginPath(); cx.arc(pos[i][0], pos[i][1], r, 0, 7); cx.fillStyle = fill; cx.fill(); if (line) { cx.strokeStyle = line; cx.lineWidth = 2; cx.stroke(); } };
  for (let i = 0; i < N; i++) {
    const now = behind(nowPeople, month, i), calm = behind(calmPeople, month, i);
    if (now && !calm) { a++; late.push([i, dot * 1.45, hit, hero]); } else if (now) { b++; late.push([i, dot * 1.05, hero, hit]); }
    else if (calm) { c++; late.push([i, dot * 1.05, paper, ink]); } else disc(i, dot * .8, base);
  }
  late.forEach(x => disc(...x));
  for (const h of hubs.slice(1)) { cx.fillStyle = ink; cx.strokeStyle = hero; cx.lineWidth = 3; cx.beginPath(); cx.rect(h.x - 5, h.y - 5, 10, 10); cx.stroke(); cx.fill(); }
  const c0 = hubs[0]; cx.fillStyle = ink; cx.beginPath(); cx.arc(c0.x, c0.y, 28, 0, 7); cx.fill();
  cx.fillStyle = hero; cx.font = '700 13px "Anek Latin",sans-serif'; cx.textAlign = 'center'; cx.fillText('Reserve', c0.x, c0.y - 2); cx.fillText('Bank', c0.x, c0.y + 12);
  if (chosen >= 0) { cx.beginPath(); cx.arc(...pos[chosen], dot * 1.4 + 6, 0, 7); cx.strokeStyle = ink; cx.lineWidth = 3; cx.stroke(); }
  $('nNew').textContent = a; $('nOld').textContent = b; $('nSpared').textContent = c;
}
cv.addEventListener('click', e => {
  const r = cv.getBoundingClientRect(), x = e.clientX - r.left, y = e.clientY - r.top; let best = 24, who = -1;
  pos.forEach((p, i) => { const d = Math.hypot(p[0] - x, p[1] - y); if (d < best) { best = d; who = i; } });
  if (who >= 0) { chosen = who; drawMap(); story(); }
});

// ---------------------------------------------------------------- one household
function story() {
  if (chosen < 0) return;
  const h = E.households.info[chosen], late = P => { let n = 0; for (let m = 0; m < M; m++) n += behind(P, m, chosen); return n; };
  const strip = P => '<div class="strip" aria-hidden="true">' + Array.from({ length: M }, (_, m) => `<i class="${behind(P, m, chosen) ? 'b' : ''}${m === month ? ' now' : ''}"></i>`).join('') + '</div>';
  const loans = [h.home && `a home loan of ${rupee(h.home)}`, h.personal && `a personal loan of ${rupee(h.personal)}`].filter(Boolean).join(' and '), times = n => n === 1 ? '1 month' : n + ' months';
  const est = current.how === 'estimate' ? ' (estimate)' : '';
  $('story').innerHTML = `<p class="headline">${h.people === 1 ? 'One person' : h.people + ' people'} living on ${rupee(h.income)} a month, with ${loans}.</p>
    <p>At the start their savings would last ${h.savings.toFixed(1)} months.${jobless(nowPeople, month, chosen) ? ` In month ${month + 1} someone at home is looking for work.` : ''}</p>
    <div>Your scenario${est}: behind for ${times(late(nowPeople))} of ${M}</div>${strip(nowPeople)}<div>Nothing changed: behind for ${times(late(calmPeople))} of ${M}</div>${strip(calmPeople)}`;
}
function pickOne() {
  const list = [], extra = i => { let n = 0; for (let m = 0; m < M; m++) n += behind(nowPeople, m, i) - behind(calmPeople, m, i); return n; };
  for (let i = 0; i < N; i++) if (behind(nowPeople, month, i) && !behind(calmPeople, month, i)) list.push(i);
  list.sort((a, b) => extra(b) - extra(a));                          // clearest cases first
  if (list.length) { chosen = list[(list.indexOf(chosen) + 1) % list.length]; drawMap(); story(); }
  else { chosen = -1; drawMap(); $('story').innerHTML = '<p class="headline">Nobody on the map is behind because of the change this month. Move a lever or the month.</p>'; }
}
$('pick').addEventListener('click', pickOne);

// ---------------------------------------------------------------- money and supply networks
const VIEWS = [['people', 'Households']]; if (E.nodes.some(n => n.money)) VIEWS.push(['money', 'Money flows']); if (E.nodes.some(n => n.supply && !n.money)) VIEWS.push(['supply', 'Supply chain']);
$('views').append(...VIEWS.map(([k, t]) => make('button', { type: 'button', textContent: t, onclick: () => setView(k) })));
function setView(k) {
  view = k; [...$('views').children].forEach((b, i) => b.setAttribute('aria-pressed', VIEWS[i][0] === k));
  $('viewPeople').hidden = k !== 'people'; $('viewFlows').hidden = k === 'people';
  if (k === 'people') { layout(); drawMap(); } else { stop(); flows(); }
}
const only = id => { const n = E.nodes.find(n => n.id === id); return n.supply && !n.money; };
function flows() {
  if (view === 'people') return;
  const svg = $('flows'), w = svg.clientWidth, h = svg.clientHeight, small = w < 560, nodes = E.nodes.filter(n => n[view]), R = small ? 29 : 43;
  const links = E.links.filter(l => view === 'supply' ? only(l.from) || only(l.to) : !only(l.from) && !only(l.to));
  const at = Object.fromEntries(nodes.map(n => [n.id, [R + 6 + n[view][0] * (w - 2 * R - 12), R + 6 + n[view][1] * (h - 2 * R - 12)]]));
  const big = Math.max(...links.filter(l => l.key && l.key !== 'repo').map(l => Math.abs(l.calm)), 1), pairs = {}, y = j => current.mean[j], e = j => current.error[j];
  const text = l => { const p = l.kind === 'points'; return Math.abs(y(l.at)) <= e(l.at) ? 'no clear change' : sign(y(l.at), p ? 2 : 1) + (p ? ' points' : '%'); };
  const tone = l => !l.key || Math.abs(y(l.at)) <= e(l.at) || Math.abs(y(l.at)) < .05 ? '--heroink' : y(l.at) > 0 ? '--up' : '--hit';
  const drawn = links.filter(l => l.key || !links.some(k => k.key && k.from === l.from && k.to === l.to)).filter((l, i, a) => l.key || a.findIndex(k => k.from === l.from && k.to === l.to) === i);
  for (const l of drawn) (pairs[[l.from, l.to].sort().join('|')] ??= []).push(l);
  let s = '<defs>' + ['--heroink', '--up', '--hit'].map(c => `<marker id="a${c}" viewBox="0 0 8 8" refX="6" refY="4" markerWidth="13" markerHeight="13" markerUnits="userSpaceOnUse" orient="auto"><path d="M0 0L8 4L0 8Z" fill="var(${c})"/></marker>`).join('') + '</defs>', labels = '';
  for (const list of Object.values(pairs)) list.forEach((l, k) => {
    const [a, b] = [l.from, l.to].sort(), P = at[a], Q = at[b], dx = Q[0] - P[0], dy = Q[1] - P[1], d = Math.hypot(dx, dy), off = (k - (list.length - 1) / 2) * (small ? 40 : 64), nx = -dy / d, ny = dx / d;
    const mid = [(P[0] + Q[0]) / 2 + nx * off, (P[1] + Q[1]) / 2 + ny * off], ctl = [(P[0] + Q[0]) / 2 + nx * off * 2, (P[1] + Q[1]) / 2 + ny * off * 2];
    const edge = (o, r) => { const q = Math.hypot(ctl[0] - o[0], ctl[1] - o[1]); return [o[0] + (ctl[0] - o[0]) / q * r, o[1] + (ctl[1] - o[1]) / q * r]; };
    const [f, t] = l.from === a ? [edge(P, R), edge(Q, R + 5)] : [edge(Q, R), edge(P, R + 5)], c = tone(l), wide = l.key && l.key !== 'repo' ? Math.max(1.5, 9 * Math.sqrt(Math.abs(l.calm) / big)) : 1.5;
    s += `<path d="M${f}Q${ctl} ${t}" fill="none" stroke="var(${c})" stroke-width="${wide.toFixed(1)}" marker-end="url(#a${c})"${l.key ? '' : ` ${view === 'supply' ? '' : 'stroke-dasharray="4 5" '}opacity=".6"`}/>`;
    if (l.key) labels += small ? `<text x="${mid[0]}" y="${mid[1] + 4}">${text(l) === 'no clear change' ? '' : text(l).replace(' points', '')}</text>` : `<text x="${mid[0]}" y="${mid[1] - 2}">${esc(l.label)}</text><text class="v" x="${mid[0]}" y="${mid[1] + 14}">${text(l) === 'no clear change' ? '' : text(l)}</text>`;
  });
  const words = t => { const o = ['']; for (const q of t.split(' ')) (o.at(-1) + ' ' + q).trim().length > 11 && o.at(-1) ? o.push(q) : o[o.length - 1] = (o.at(-1) + ' ' + q).trim(); return o; };
  for (const n of nodes) {
    const [x, q] = at[n.id], j = METRICS.findIndex(m => m.key === n.metric), hot = j >= 0 && Math.abs(y(j)) > e(j), c = !hot ? '--heroink' : y(j) > 0 ? '--up' : '--hit', line = words(n.id), extra = j >= 0 ? [hot ? sign(y(j), 1) + '%' : 'no change'] : [], all = [...line, ...extra], z = small ? 9 : 12.5;
    s += `<circle cx="${x}" cy="${q}" r="${R}" fill="var(${c})"/>` + all.map((t, k) => `<text class="node" style="font-size:${z}px" x="${x}" y="${q + (k - (all.length - 1) / 2) * z * 1.05 + z * .35}">${esc(t)}</text>`).join('');
  }
  svg.innerHTML = s + labels;
  $('flowCaption').textContent = (view === 'money' ? `Average month in year ${year + 1}, after inflation. Thicker lines carry more money. ` : `What each sector supplies to others. The figure in each circle is the change in its output in year ${year + 1}. `) + (current.how === 'none' ? 'Nothing has changed yet.' : 'Pink means less than without the change, green means more. No figure means no clear change.');
  $('flowList').innerHTML = links.map(l => `<li>${esc(l.from)} to ${esc(l.to)}: ${esc(l.label)}${l.key ? `, <b>${text(l)}</b>` : view === 'money' ? ' (not measured here)' : ''}</li>`).join('');
}

// ---------------------------------------------------------------- effects over time
$('tabs').append(...MAIN.map(i => make('button', { type: 'button', textContent: METRICS[i].label, onclick: () => setMetric(i) })));
if (METRICS.length > MAIN.length) { $('more').append(make('option', { value: '', textContent: `Choose from ${METRICS.length - MAIN.length} more` }), ...METRICS.map((m, i) => i).filter(i => !MAIN.includes(i)).map(i => make('option', { value: i, textContent: METRICS[i].label })));
  $('more').addEventListener('change', e => { if (e.target.value) setMetric(+e.target.value); }); } else $('moreBox').hidden = true;
function setMetric(i) { metric = i; $('more').value = MAIN.includes(i) ? '' : i; chart(); causes(); rank(); }
const lines = () => [{ name: nameOf(state), r: current, color: '--change' }, ...saved.map(x => ({ name: x.name, r: result(x.state), color: x.color }))];
let scale = null;
function chart() {
  const i = metric, svg = $('chart'), w = svg.clientWidth, h = 360, L = 62, R = 16, T = 14, B = 34, rows = lines().map(l => ({ ...l, ...series(l.r, i) })), m = METRICS[i], all = rows.flatMap((l, k) => k ? l.v : [...l.v.map((x, t) => x + l.e[t]), ...l.v.map((x, t) => x - l.e[t])]);
  [...$('tabs').children].forEach((b, k) => b.setAttribute('aria-pressed', MAIN[k] === i));
  let lo = Math.min(0, ...all), hi = Math.max(0, ...all); if (hi - lo < 1e-9) { lo = -1; hi = 1; }
  const raw = (hi - lo) / 5, p = 10 ** Math.floor(Math.log10(raw)), step = [1, 2, 5, 10].map(k => k * p).find(k => k >= raw * .999); lo = Math.floor(lo / step + 1e-9) * step; hi = Math.ceil(hi / step - 1e-9) * step;
  const x = t => L + (w - L - R) * t / (M - 1), y = v => T + (h - T - B) * (hi - v) / (hi - lo), dec = Math.max(0, -Math.floor(Math.log10(step) + 1e-9)); let s = '';
  for (let k = lo; k <= hi + step / 2; k += step) s += `<line x1="${L}" x2="${w - R}" y1="${y(k)}" y2="${y(k)}" stroke="var(--line)" stroke-width="${Math.abs(k) < step / 2 ? 0 : 1}"/><text x="${L - 8}" y="${y(k) + 5}" text-anchor="end">${sign(k, dec)}${m.kind === 'percent' ? '%' : ''}</text>`;
  s += `<line x1="${L}" x2="${w - R}" y1="${y(0)}" y2="${y(0)}" stroke="var(--soft)" stroke-width="1.5"/>`;
  [0, 11, 23, 35].filter(t => t < M).forEach(t => s += `<text x="${x(t)}" y="${h - 8}" text-anchor="${t ? t === M - 1 ? 'end' : 'middle' : 'start'}">${t && w < 500 ? '' : 'Month '}${t + 1}</text>`);
  const now = rows[0], path = v => 'M' + v.map((q, t) => `${x(t)},${y(q)}`).join('L');
  s += `<path d="${path(now.v.map((q, t) => q + now.e[t]))}L${now.v.map((q, t) => `${x(t)},${y(q - now.e[t])}`).reverse().join('L')}Z" fill="var(--change)" opacity=".17"/>`;
  for (const l of rows.slice().reverse()) s += `<path d="${path(l.v)}" fill="none" stroke="var(${l.color})" stroke-width="${l === now ? 3 : 2}"${l.r.how === 'estimate' ? ' stroke-dasharray="7 4"' : ''}/>`;
  svg.innerHTML = s + '<g id="hover"></g>'; scale = { L, R, w, x, y, rows, i };
  $('chartTitle').textContent = `${m.long}: change caused by the scenario${m.kind === 'percent' ? '' : m.kind === 'points' ? ', in percentage points' : m.unit ? ', ' + m.unit : ''}`;
  $('legend').innerHTML = rows.map(l => `<li><i style="background:var(${l.color})"></i>${esc(l.name)}${l.r.how === 'estimate' ? ' (estimate, dashed)' : ''}</li>`).join('');
  $('table').innerHTML = `<thead><tr><th>Month</th>${rows.map(l => `<th>${esc(l.name)}</th>`).join('')}</tr></thead><tbody>${Array.from({ length: M }, (_, t) => `<tr><th>${t + 1}</th>${rows.map(l => `<td>${change(l.v[t], i)}</td>`).join('')}</tr>`).join('')}</tbody>`;
  $('tip').hidden = true;
}
$('chart').addEventListener('pointermove', ev => {
  if (!scale) return;
  const s = scale, r = $('chart').getBoundingClientRect(), t = Math.max(0, Math.min(M - 1, Math.round((ev.clientX - r.left - s.L) / (s.w - s.L - s.R) * (M - 1)))), tip = $('tip');
  $('hover').innerHTML = `<line x1="${s.x(t)}" x2="${s.x(t)}" y1="14" y2="326" stroke="var(--soft)"/>` + s.rows.map(l => `<circle cx="${s.x(t)}" cy="${s.y(l.v[t])}" r="5" fill="var(${l.color})" stroke="var(--bg)" stroke-width="2"/>`).join('');
  tip.hidden = false; tip.innerHTML = `<b>Month ${t + 1}</b>` + s.rows.map((l, k) => `<div><i style="background:var(${l.color})"></i>${esc(l.name)}: ${change(l.v[t], s.i)}${k ? '' : ` (±${l.e[t].toFixed(digits(s.i))})`}</div>`).join('');
  tip.style.left = Math.max(0, Math.min(s.w - tip.offsetWidth, s.x(t) + 12)) + 'px'; tip.style.top = $('chart').offsetTop + 8 + 'px';
});
$('chart').addEventListener('pointerleave', () => { $('tip').hidden = true; $('hover') && ($('hover').innerHTML = ''); });

// ---------------------------------------------------------------- bars
function bars(el, rows, fmt, max, cls = '') {                      // rows: [label, value]; negatives grow left of zero
  const low = Math.min(0, ...rows.map(r => r[1])), top = Math.max(max, 0), span = top - low || 1, z = -low / span * 100;
  el.innerHTML = rows.map(([l, v]) => { const w = Math.abs(v) / span * 100;
    return `<div class="row"><div>${esc(l)}</div><div class="track"><b class="${cls} ${v < 0 ? 'neg' : ''}" style="width:${w}%;margin-left:${v < 0 ? z - w : z}%"></b><span>${fmt(v)}</span></div></div>`; }).join('');
}
const soft = x => /^[A-Z][a-z]/.test(x) ? x[0].toLowerCase() + x.slice(1) : x;      // keeps EMI, GDP and GST in capitals
const groups = () => { const g = current.groups; bars($('groups'), g.map((v, i) => [i === 0 ? 'Poorest tenth' : i === 9 ? 'Richest tenth' : 'Group ' + (i + 1), v]), v => sign(v), Math.max(...g, 1), 'c'); };
function causes() {
  const r = current, i = metric, name = soft(METRICS[i].long), rows = r.parts.map(q => [`${q.v.label}: ${brief(q.v, q.i)}`, q.r.mean[i]]).sort((a, b) => Math.abs(b[1]) - Math.abs(a[1]));
  $('causeText').textContent = !rows.length ? 'Move a lever to see what it does and why.' : rows.length === 1 ? `Change in ${name} in year ${year + 1}.` : `Change in ${name} in year ${year + 1} from each lever, run on its own.`;
  if (rows.length > 1) rows.push([r.how === 'model' ? 'All together, run by the model' : 'All together, estimate', r.mean[i]]);
  bars($('causes'), rows, v => change(v, i), Math.max(...rows.map(q => q[1]), 0));
  $('explain').innerHTML = r.parts.map(q => `<h3>${esc(q.v.label)}: ${esc(show(q.v, calmAt(q.v)))} to ${esc(show(q.v, q.i))}</h3><p>${esc(q.v.explain)}</p><p class="small">Source of the normal setting: ${esc(q.v.source)}.</p>`).join('');
}

// ---------------------------------------------------------------- comparing
const SLOTS = ['--s2', '--s3', '--s4'];
const nameOf = s => { const k = SCENES.find(x => same(x.state, s)); if (k) return k.name; const on = moved(s); return !on.length ? 'Nothing changed' : on.length === 1 ? `${LEVER[on[0]].label} ${brief(LEVER[on[0]], s[on[0]])}` : `Your mix of ${on.length} levers`; };
function keep(s, name = nameOf(s)) { if (saved.length >= 3) return false; const color = SLOTS.find(c => !saved.some(x => x.color === c)); if (saved.some(x => x.name === name)) name += ` (${saved.length + 1})`; saved.push({ state: { ...s }, name, color }); return true; }
function versus() {
  const cols = [{ name: nameOf(state), r: current, s: state, now: true }, ...saved.map(x => ({ name: x.name, r: result(x.state), s: x.state, x }))], many = cols.some(c => c.r.how === 'estimate'), t = $('versus');
  const cell = (c, i) => { const v = c.r.mean[i], faint = Math.abs(v) <= c.r.error[i], g = METRICS[i].good; return `<td class="${faint ? 'faint' : g === 'none' ? '' : (v > 0) === (g === 'up') ? 'better' : 'worse'}">${change(v, i)}${faint || g === 'none' ? '' : (v > 0) === (g === 'up') ? ' <small>better</small>' : ' <small>worse</small>'}</td>`; };
  t.innerHTML = `<thead><tr><th>Measure</th>${cols.map(c => `<th><b>${esc(c.name)}</b><small>${c.now ? 'on screen now, ' : ''}${{ none: 'no change', model: 'model result', estimate: 'estimate' }[c.r.how]}</small></th>`).join('')}</tr></thead><tbody>
    <tr><th>Levers moved</th>${cols.map(c => `<td class="set">${moved(c.s).map(p => `${esc(LEVER[p].label)}: ${esc(brief(LEVER[p], c.s[p]))}`).join('<br>') || 'None'}</td>`).join('')}</tr>
    ${MAIN.concat(MAIN.includes(metric) ? [] : [metric]).map(i => `<tr><th>${esc(METRICS[i].label)}</th>${cols.map(c => cell(c, i)).join('')}</tr>`).join('')}<tr><th></th>${cols.map((c, k) => `<td>${c.now ? '' : `<button type="button" data-open="${k - 1}">Open</button> <button type="button" data-drop="${k - 1}">Remove</button>`}</td>`).join('')}</tr></tbody>`;
  $('save').disabled = saved.length >= 3 || !current.on.length; $('save').textContent = saved.length >= 3 ? 'Remove one to keep another' : 'Keep the current scenario';
}
$('versus').addEventListener('click', e => { const { open, drop } = e.target.dataset; if (open) { state = { ...saved[open].state }; update(); } if (drop) { saved.splice(drop, 1); update(); } });
$('save').addEventListener('click', () => { keep(state); update(); });
const write = s => moved(s).map(p => `${p}:${LEVER[p].values[s[p]]}`).join(',');
$('share').addEventListener('click', async () => { const url = location.href.split('#')[0] + '#s=' + [state, ...saved.map(x => x.state)].map(write).join(';'); try { await navigator.clipboard.writeText(url); $('shareNote').textContent = 'Link copied.'; } catch { history.replaceState(null, '', url); $('shareNote').textContent = 'The link is in the address bar.'; } });
function read(text) {                                                 // links hold lever names and values; anything unknown is ignored
  const spot = (p, x) => Object.hasOwn(LEVER, p) ? LEVER[p].values.findIndex(v => String(v) === x) : -1;
  const list = decodeURIComponent(text).split(';').map(t => Object.fromEntries(t.split(',').map(q => q.split(':')).map(([p, x]) => [p, spot(p, x)]).filter(q => q[1] >= 0)));
  state = list[0]; list.slice(1, 4).filter(s => moved(s).length).forEach(s => keep(s));
}

// ---------------------------------------------------------------- which levers matter
function rank() {
  const i = metric, rows = E.levers.map(v => { const y = v.runs.map((r, k) => r ? [r.mean[year][i], k, Math.abs(r.mean[year][i]) > r.error[year][i]] : [0, k, false]).filter(q => q[2] || !q[0]), a = y.map(q => q[0]); return { v, lo: Math.min(0, ...a), hi: Math.max(0, ...a), y }; }).filter(r => r.hi - r.lo > 1e-6).sort((a, b) => (b.hi - b.lo) - (a.hi - a.lo));
  const top = rows.slice(0, 14), lo = Math.min(...top.map(r => r.lo), 0), hi = Math.max(...top.map(r => r.hi), 0), at = x => (x - lo) / (hi - lo || 1) * 64 + 18;
  $('rankText').textContent = top.length ? `Change in ${soft(METRICS[i].long)} in year ${year + 1}, from the weakest to the strongest tested setting of each lever. The order depends on how far each lever was tested, and every effect here is a model run. Select a name to try its strongest setting.` : `No lever clearly moves ${soft(METRICS[i].long)}.`;
  $('rank').innerHTML = top.map((r, k) => { const best = r.y.reduce((a, b) => Math.abs(b[0]) > Math.abs(a[0]) ? b : a); return `<div class="row"><button type="button" class="link" data-p="${esc(r.v.param)}" data-i="${best[1]}">${esc(r.v.label)}</button><div class="rg"><i style="left:${at(0)}%"></i><b style="left:${at(r.lo)}%;width:${at(r.hi) - at(r.lo)}%"></b>${r.lo < 0 ? `<span style="right:${100 - at(r.lo) + 1}%">${sign(r.lo, digits(i))}</span>` : ''}${r.hi > 0 ? `<span style="left:${at(r.hi) + 1}%">${sign(r.hi, digits(i))}</span>` : ''}</div></div>`; }).join('');
  $('settings').innerHTML = `<caption class="small">${esc(METRICS[i].long)}, average change in year ${year + 1}, each setting run on its own</caption><thead><tr><th>Lever</th><th>Setting</th><th>Change</th><th>Chance error</th></tr></thead><tbody>${E.levers.flatMap(v => v.runs.map((r, k) => r ? `<tr><th>${esc(v.label)}</th><td>${esc(show(v, k))}${Object.keys(v.needs).length ? ' <small>with ' + Object.entries(fromSet(v.needs)).map(([p, j]) => esc(LEVER[p].label + ' ' + brief(LEVER[p], j))).join(', ') + '</small>' : ''}</td><td>${change(r.mean[year][i], i)}</td><td>±${r.error[year][i].toFixed(digits(i))}</td></tr>` : '')).join('')}</tbody>`;
}
$('rank').addEventListener('click', e => { if (e.target.dataset.p) { const v = LEVER[e.target.dataset.p]; state = {}; move(v, +e.target.dataset.i); update(); $('controls').querySelector(`[data-p="${CSS.escape(v.param)}"]`).closest('details').open = true; scrollTo({ top: 0, behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' }); } });

// ---------------------------------------------------------------- fixed sections
bars($('routes'), [['Smaller new loans', E.routes.credit], ['Firms invest less', E.routes.firms], ['Higher EMIs on old loans', E.routes.emi], ['Savers earn more', E.routes.money], ['Home and share prices, and the rest', E.routes.other], ['All together', E.routes.all]], v => sign(v) + '%', Math.max(...Object.values(E.routes)));
$('whyText').textContent = `Repo rate at ${(E.route_rate * 100).toFixed(1)}%, with the main routes opened one at a time. Change in households missing an EMI in year 2.`;
function credit() {
  const c = E.credit.curve[$('approve').value - 1], n = c.approved * 1000, s = Math.round(n * c.score), m = Math.round(n * c.model);
  $('approveOut').textContent = Math.round(n); bars($('credits'), [['Credit score only', s], ['Trained model', m]], v => v + ' default', 90);
  $('creditText').textContent = c.approved === 1 ? 'Approve everyone and there is nothing to choose, so both let in the same people.' : `The model approves as many people and lets in ${s - m} fewer who default.`;
}
$('approve').addEventListener('input', credit);
{ // checks against published figures: rows come from eco/validation.py, run on this same world
  const unit = u => u === '%' ? '%' : u ? ' ' + u : '', num = (x, u, d) => x.toFixed(d) + unit(u), kinds = { TEST: 'Test', TUNED: 'Tuned to fit', INPUT: 'Typed in' }, web = x => /^https:/.test(x) ? x : null;
  const row = c => { const d = /quarter of/i.test(c.label) ? 0 : Math.abs(c.high) < 3 ? 2 : 1, name = web(c.source) ? `<a href="${esc(c.source)}">${esc(c.label)}</a>` : esc(c.label);
    return `<tr><td>${name}</td><td>${num(c.eco, c.unit, d)}${c.margin >= .5 / 10 ** d ? ` <small>±${c.margin.toFixed(d)}</small>` : ''}</td><td>${c.low.toFixed(d)} to ${num(c.high, c.unit, d)}</td><td>${c.verdict[0].toUpperCase() + c.verdict.slice(1)}</td><td>${kinds[c.kind]}</td></tr>`; };
  const order = ['TEST', 'TUNED', 'INPUT'], tests = E.checks.filter(c => c.kind === 'TEST'), good = tests.filter(c => c.verdict === 'in range').length;
  $('checks').innerHTML = order.flatMap(k => E.checks.filter(c => c.kind === k)).map(row).join('') + [['Banks that failed with nothing changed', String(E.failures_calm), '0', E.failures_calm ? 'Not met' : 'Met', 'Test'], ['Every rupee accounted for, every month', 'Yes', 'Yes', 'Met', 'Test']].map(r => `<tr>${r.map(c => `<td>${c}</td>`).join('')}</tr>`).join('');
  $('checkText').textContent = `${good} of ${tests.length} real tests against published figures for India come out in range. "Tuned to fit" means a setting was adjusted until the figure matched, and "Typed in" means it was given to the model, so neither is evidence.`;
  const sp = E.checks.find(c => c.key === 'spending_gini');     // a second survey, shown but never counted: docs/reports/step-18-families.md
  if (sp) { $('surveys').hidden = false; $('surveyText').innerHTML = `Spending inequality in Eco is ${sp.eco.toFixed(1)}. The official survey gives ${sp.low.toFixed(1)} to ${sp.high.toFixed(1)}, so this counts as a miss. Another national survey, by the research group PRICE, gives <a href="https://price360.in/uploads/publications/pdf/sa_lx_46_151125_rajesh%20shukla_7780.pdf">32.5 to 46.2</a>, and 35.7 in 2022-23. Eco fits that one, and its income check uses the same survey. I found the second figure only after seeing the miss, so it does not change the score.`; }
}
{ // estimate against model
  const t = E.mixes.tests, g = t.map(x => x.guess[1][MISSED]), m = t.map(x => x.model[1][MISSED]), right = t.filter(x => Math.sign(x.guess[1][MISSED]) === Math.sign(x.model[1][MISSED])).length;
  $('mixCount').textContent = t.length; $('mixText').textContent = `I ran ${t.length} random mixes of two or more levers and compared each with the page's estimate for year 2. The direction of missed EMIs was right in ${right} of ${t.length}, and the typical gap was ${E.mixes.typical[1][MISSED].toFixed(1)} percentage points of the change. Extreme mixes are worse, so the range shown beside an estimate grows with the size of the effects.`;
  const draw = () => { const svg = $('mix'), w = svg.clientWidth, h = 340, lo = Math.min(...g, ...m, 0), hi = Math.max(...g, ...m), raw = (hi - lo) / 4, p = 10 ** Math.floor(Math.log10(raw)), st = [1, 2, 5, 10].map(k => k * p).find(k => k >= raw), a = Math.floor(lo / st) * st, b = Math.ceil(hi / st) * st, x = v => 60 + (w - 76) * (v - a) / (b - a), y = v => 10 + (h - 60) * (b - v) / (b - a); let s = '';
    for (let k = a; k <= b + 1e-9; k += st) s += `<line x1="60" x2="${w - 16}" y1="${y(k)}" y2="${y(k)}" stroke="var(--line)"/><text x="52" y="${y(k) + 5}" text-anchor="end">${sign(k, 0)}%</text><text x="${x(k)}" y="${h - 28}" text-anchor="${k + st > b + 1e-9 ? 'end' : 'middle'}">${sign(k, 0)}%</text>`;
    svg.innerHTML = s + `<line x1="${x(a)}" y1="${y(a)}" x2="${x(b)}" y2="${y(b)}" stroke="var(--soft)" stroke-dasharray="4 4"/>` + g.map((q, i) => `<circle cx="${x(q)}" cy="${y(m[i])}" r="5" fill="var(--bar)" stroke="var(--bg)" stroke-width="1.5"><title>${esc(Object.entries(t[i].set).map(([p, v]) => LEVER[p].label + ' ' + brief(LEVER[p], LEVER[p].values.indexOf(v))).join(', '))}: estimate ${sign(q)}%, model ${sign(m[i])}%</title></circle>`).join('') + `<text x="${w - 16}" y="${h - 6}" text-anchor="end">Page's estimate</text><text x="66" y="22">Model result</text>`; };
  draw(); new ResizeObserver(draw).observe($('mix'));
}
const NAMES = { invest_reaction: 'How strongly firms react to loan cost', borrower_buffer: 'Savings borrowers keep', stabiliser: 'How hard government fights slumps', invest_months: 'How slowly firms change plans', profit_tax: 'Profit tax', capital_months: 'Machines firms need' };
{ const g = E.guesses.map(x => ({ n: NAMES[x.parameter], a: Math.min(+x['missed at low'], +x['missed at high']), b: Math.max(+x['missed at low'], +x['missed at high']) })), up = g.every(x => x.a > 0), top = Math.max(...g.map(x => x.b)) * 1.25;
  $('guessText').textContent = `Many settings are my guesses. I moved ${g.length} of them one at a time in the first, simpler version of Eco, and repeated a rate rise to 9.5%. ${up ? 'More households fell behind every time' : 'The direction was not always the same'}, but the size changed a lot. Each bar shows the range.`;
  $('guesses').innerHTML = g.filter(x => x.n).slice(0, 6).map(x => `<div class="row"><div>${x.n}</div><div class="rg"><b style="left:${x.a / top * 100}%;width:${(x.b - x.a) / top * 100}%"></b><span style="right:${100 - x.a / top * 100 + 1.5}%">${sign(x.a, 0)}%</span><span style="left:${x.b / top * 100 + 1.5}%">${sign(x.b, 0)}%</span></div></div>`).join(''); }
const size = n => n >= 1e6 ? n / 1e6 + ' million' : n.toLocaleString('en-IN');
$('sizes').innerHTML = E.sizes.map(s => `<div><strong>${sign(+s.missed)}%</strong>households behind with ${size(+s.citizens)} citizens. ${s.runs > 1 ? `Average of ${s.runs} pairs of worlds` : 'One pair of worlds'}.</div>`).join('');
$('who').innerHTML = [['Citizens and households', 'Work, earn, borrow, shop and save. Households share one budget.'], ['Firms', 'Hire, set prices, invest and borrow.'], [`${members.length} banks`, 'Take deposits, lend to households and firms, and lend to each other.'], ['Fintech lenders and a credit bureau', 'Small unsecured loans and a score for each household. Banks lend to them.'], ['Government', 'Taxes, spends, borrows and rescues failed banks.'], ['Reserve bank', 'Sets the repo rate and the rules banks follow.'], ...(E.nodes.some(n => n.id === 'Rest of the world') ? [['Rest of the world', 'Buys our exports, sells us oil and goods, and lends and invests here.']] : [])].map(r => `<div><dt>${r[0]}</dt><dd>${r[1]}</dd></div>`).join('');
$('basis').textContent = `Average of ${E.seeds} pairs of worlds with ${E.citizens.toLocaleString('en-IN')} citizens each. The shaded band shows how sure the average is. Another set of worlds can still land a little outside it, and it does not include doubt about the model itself.`;

// ---------------------------------------------------------------- controls
let nudge = '';
function move(v, i) {
  state[v.param] = i; nudge = '';
  if (i !== calmAt(v)) {
    for (const [p, j] of Object.entries(fromSet(v.needs))) if ((state[p] ?? calmAt(LEVER[p])) === calmAt(LEVER[p])) { state[p] = j; nudge += `Also set ${LEVER[p].label} to ${show(LEVER[p], j)}, because ${v.label} does little without it. `; }
    for (const p of v.clears ?? []) if (LEVER[p] && moved(state).includes(p)) { delete state[p]; nudge += `Put ${LEVER[p].label} back to normal, because the two cannot be used together. `; }
  }
  for (const u of E.levers) if (moved(state).includes(u.param)) for (const p of Object.keys(u.needs)) if (!moved(state).includes(p)) { delete state[u.param]; nudge += `Put ${u.label} back to normal, because it does little without ${LEVER[p].label}. `; }
}
const rowsOf = {};
for (const g of E.groups) {
  const list = E.levers.filter(v => v.group === g), box = make('details', { className: 'group' }, make('summary', {}, make('span', { textContent: g }), make('em')));
  for (const v of list) {
    const id = 'l-' + v.param, bool = typeof v.default === 'boolean', out = make('output', { htmlFor: id }), input = bool ? make('input', { type: 'checkbox', id }) : make('input', { type: 'range', id, min: 0, max: v.values.length - 1, step: 1 });
    input.dataset.p = v.param; input.addEventListener('input', () => { move(v, bool ? v.values.indexOf(input.checked) : +input.value); update(); });
    const tick = bool ? '' : make('i', { className: 'tick' }); if (tick) tick.style.left = `calc(15px + ${calmAt(v) / (v.values.length - 1)} * (100% - 30px))`;
    const row = make('div', { className: 'lever' + (bool ? ' bool' : '') }, make('label', { htmlFor: id }, v.label), out, make('div', { className: 'slide' }, tick, input), make('p', { className: 'tellme', textContent: v.explain }));
    rowsOf[v.param] = { row, input, out, v, box }; box.append(row);
  }
  $('controls').append(box);
}
function paint() {
  const on = moved(state);
  for (const { row, input, out, v } of Object.values(rowsOf)) {
    const i = state[v.param] ?? calmAt(v), txt = show(v, i); row.classList.toggle('on', on.includes(v.param)); out.textContent = txt;
    if (input.type === 'checkbox') input.checked = v.values[i]; else { input.value = i; input.setAttribute('aria-valuetext', txt + (i === calmAt(v) ? ', normal' : '')); }
  }
  for (const box of $('controls').children) { const n = [...box.querySelectorAll('.lever.on')].length; box.querySelector('em').textContent = n ? `${n} moved` : ''; }
  [...$('scenarios').children].forEach((b, k) => b.setAttribute('aria-pressed', !!SCENES[k] && same(SCENES[k].state, state)));
  $('note').textContent = nudge; $('reset').disabled = !on.length;
}
const openMoved = () => { for (const { box, v } of Object.values(rowsOf)) if (moved(state).includes(v.param)) box.open = true; };
$('search').addEventListener('input', e => { const q = e.target.value.trim().toLowerCase(); let hits = 0;
  for (const box of $('controls').children) { let any = false; for (const r of box.querySelectorAll('.lever')) { const v = rowsOf[r.querySelector('input').dataset.p].v, hit = !q || [v.label, v.group, v.explain].join(' ').toLowerCase().includes(q); r.hidden = !hit; any ||= hit; hits += hit; } box.hidden = !any; if (q) box.open = any; else box.open = false; }
  if (!q) openMoved(); $('note').textContent = hits ? '' : 'No lever matches. Try tax, loan, price or bank.'; });
$('reset').addEventListener('click', () => { state = {}; nudge = ''; update(); });
$('scenarios').append(...SCENES.map(s => make('button', { type: 'button', textContent: s.name, title: s.text, onclick: () => { state = { ...s.state }; nudge = s.text; if (s.year) setYear(s.year - 1); update(); openMoved(); } })));

// ---------------------------------------------------------------- everything that follows a change
let current = result(state);
function readout() {
  const r = current, big = i => Math.abs(r.mean[i]) > r.error[i], about = r.how === 'estimate' ? 'about ' : '', m = r.mean[MISSED], u = r.mean[JOBS];
  $('kind').textContent = { none: 'Nothing changed', model: 'Model result', estimate: 'Estimate' }[r.how]; $('kind').dataset.how = r.how;
  const a = big(MISSED) ? `${about}${Math.abs(m).toFixed(0)}% ${m > 0 ? 'more' : 'fewer'} households miss an EMI` : 'the number of missed EMIs does not clearly change', b = big(JOBS) ? `unemployment is ${about}${Math.abs(u).toFixed(1)} points ${u > 0 ? 'higher' : 'lower'}` : 'unemployment does not clearly change', cap = t => t[0].toUpperCase() + t.slice(1);
  $('headline').textContent = r.how === 'none' ? 'Both worlds are identical. Move a lever to pull them apart.' : `${cap(a)}, and ${b}.${r.failures >= Math.max(5, 2 * E.failures_calm) ? ` More banks fail: ${r.failures}${r.how === 'estimate' ? ' or so' : ''} instead of ${E.failures_calm}, counted over all ${E.seeds} worlds.` : ''}`;
  $('sure').textContent = r.how === 'none' ? '' : r.how === 'model' ? `This exact scenario was run in ${E.seeds} pairs of worlds. Figures are averages over year ${year + 1}.` : 'This exact mix was not run. The page adds up what each lever does on its own, so treat it as a rough guide.';
  $('strip').innerHTML = MAIN.filter(i => METRICS[i].key !== 'household_debt').slice(0, 9).map(i => `<div><dt>${esc(METRICS[i].label)}</dt><dd class="${big(i) ? '' : 'faint'}">${change(r.mean[i], i)}</dd><dd class="small">${r.how === 'none' ? '' : big(i) ? `±${r.error[i].toFixed(digits(i))}` : 'no clear change'}</dd></div>`).join('');
}
async function update() {
  const mine = ++ticket; current = result(state); paint(); readout(); groups(); rank(); document.querySelectorAll('.yr').forEach(e => e.textContent = `year ${year + 1}`); [...$('years').children].forEach((b, y) => b.setAttribute('aria-pressed', y === year)); causes(); versus(); flows();
  try { await Promise.all([current, ...saved.map(x => result(x.state))].flatMap(wants).map(load)); }
  catch { if (mine === ticket) $('note').textContent = 'The monthly figures did not load. Check your connection and move the lever again.'; return; }
  if (mine !== ticket) return;                                        // a newer change is already on its way
  nowPeople = mapFor(current); drawMap(); chart(); chosen >= 0 ? story() : pickOne();
}
$('years').append(...E.mixes.share.map((_, y) => make('button', { type: 'button', textContent: `Year ${y + 1}`, onclick: () => { setYear(y); update(); } })));
function setYear(y) { year = y; month = 12 * y + 5; $('month').value = month + 1; $('monthOut').textContent = month + 1; }
function setMonth(m) { month = m; $('month').value = m + 1; $('monthOut').textContent = m + 1; drawMap(); story(); }
const stop = () => { clearInterval(timer); timer = 0; $('play').textContent = 'Play'; };
$('month').max = M; $('month').addEventListener('input', e => { stop(); setMonth(e.target.value - 1); });
$('play').addEventListener('click', () => { if (timer) return stop(); if (month === M - 1) setMonth(0); $('play').textContent = 'Pause'; timer = setInterval(() => month < M - 1 ? setMonth(month + 1) : stop(), 350); });

const first = ['Failed monsoon', 'Hard year'].map(n => SCENES.find(s => s.name === n)).find(Boolean) ?? SCENES[0], help = SCENES.find(s => s.name === first?.name + ' with help');
if (location.hash.startsWith('#s=')) read(location.hash.slice(3)); else if (first) { state = { ...first.state }; nudge = first.text; if (first.year) { year = first.year - 1; month = 12 * year + 5; } if (help) keep(help.state); }
credit(); setYear(year); setView('people'); openMoved(); update();
let seen = innerWidth; const redraw = () => { layout(); drawMap(); flows(); if (scale) chart(); };
const sizer = new ResizeObserver(() => { if (innerWidth !== seen || view === 'people' && (cv.clientWidth !== W || cv.clientHeight !== HT) || scale && $('chart').clientWidth !== scale.w) { seen = innerWidth; redraw(); } }); sizer.observe(cv); sizer.observe($('chart')); sizer.observe($('flows'));
new MutationObserver(drawMap).observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] });
matchMedia('(prefers-color-scheme: dark)').addEventListener('change', drawMap); document.fonts?.ready.then(drawMap);
}
