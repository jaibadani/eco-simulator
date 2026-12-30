{
const E = window.ECO, $ = id => document.getElementById(id), CALM = E.rates.indexOf(5.5), N = E.households.info.length, M = E.months;
const bytes = s => Uint8Array.from(atob(s), c => c.charCodeAt(0));
const H = { state: bytes(E.households.state), burden: bytes(E.households.burden), savings: bytes(E.households.savings) };
const at = (r, m, i) => (r * M + m) * N + i;
const behind = (r, m, i) => H.state[at(r, m, i)] & 1;
const sign = (x, d = 1) => { const v = Math.abs(x).toFixed(d); return (+v === 0 ? '' : x > 0 ? '+' : '−') + v; };
const rupee = x => '₹' + Math.round(x).toLocaleString('en-IN');
let rate = 10, month = 17, chosen = -1, metric = 0, timer = 0;

// colours come from the stylesheet so both themes work
const probe = document.body.appendChild(document.createElement('i')); probe.hidden = true;
const col = v => { probe.style.color = `var(${v})`; return getComputedStyle(probe).color; };

// ---------------------------------------------------------------- the map
const cv = $('map'), cx = cv.getContext('2d'); let pos = [], hubs = [], W = 0, HT = 0, dot = 4;
const members = Array.from({ length: 20 }, () => []);
E.households.info.forEach((h, i) => members[h.bank].push(i));
function layout() {
  const d = devicePixelRatio || 1; W = cv.clientWidth; HT = cv.clientHeight; cv.width = W * d; cv.height = HT * d; cx.setTransform(d, 0, 0, d, 0, 0);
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
  const ink = col('--heroink'), base = col('--dot'), hit = col('--hit'), paper = col('--paper'), hero = col('--hero'); let a = 0, b = 0, c = 0;
  cx.clearRect(0, 0, W, HT); cx.strokeStyle = ink; cx.globalAlpha = .4; cx.lineWidth = 1.5;
  for (const h of hubs.slice(1)) { cx.beginPath(); cx.moveTo(hubs[0].x, hubs[0].y); cx.lineTo(h.x, h.y); cx.stroke(); }
  cx.globalAlpha = 1;
  const late = [];
  const disc = (i, r, fill, line) => { cx.beginPath(); cx.arc(pos[i][0], pos[i][1], r, 0, 7); cx.fillStyle = fill; cx.fill(); if (line) { cx.strokeStyle = line; cx.lineWidth = 2; cx.stroke(); } };
  for (let i = 0; i < N; i++) {
    const now = behind(rate, month, i), calm = behind(CALM, month, i);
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
  const h = E.households.info[chosen], k = at(rate, month, chosen), late = r => { let n = 0; for (let m = 0; m < M; m++) n += behind(r, m, chosen); return n; };
  const strip = r => '<div class="strip" aria-hidden="true">' + Array.from({ length: M }, (_, m) => `<i class="${behind(r, m, chosen) ? 'b' : ''}${m === month ? ' now' : ''}"></i>`).join('') + '</div>';
  const loans = [h.home && `a home loan of ${rupee(h.home)}`, h.personal && `a personal loan of ${rupee(h.personal)}`].filter(Boolean).join(' and ');
  const times = n => n === 1 ? '1 month' : n + ' months', b = H.burden[k], s = H.savings[k] / 10;
  $('story').innerHTML = `<p class="headline">${h.people === 1 ? 'One person' : h.people + ' people'} living on ${rupee(h.income)} a month, with ${loans}.</p>
    <p>In month ${month + 1} at ${E.rates[rate].toFixed(1)}%, ${b ? `their EMI is ${b >= 250 ? 'more than 250' : b}% of usual income` : 'they have no EMI to pay'}. Savings would last ${s >= 25 ? '25 or more' : s.toFixed(1)} months.${H.state[k] & 2 ? ' Someone at home is looking for work.' : ''}</p>
    <div>Repo rate at ${E.rates[rate].toFixed(1)}%: behind for ${times(late(rate))} of 36</div>${strip(rate)}<div>Repo rate at 5.5%: behind for ${times(late(CALM))} of 36</div>${strip(CALM)}`;
}
$('pick').addEventListener('click', () => {
  const list = []; for (let i = 0; i < N; i++) if (behind(rate, month, i) && !behind(CALM, month, i)) list.push(i);
  const extra = i => { let n = 0; for (let m = 0; m < M; m++) n += behind(rate, m, i) - behind(CALM, m, i); return n; };
  list.sort((a, b) => extra(b) - extra(a));                          // clearest cases first
  if (list.length) { chosen = list[(list.indexOf(chosen) + 1) % list.length]; drawMap(); story(); }
  else $('story').innerHTML = '<p class="headline">Nobody on the map is behind because of the change this month. Move the rate or the month.</p>';
});

// ---------------------------------------------------------------- effects over time
const METRICS = [['Missed EMIs', 'Households missing an EMI', '%'], ['Unemployment', 'Unemployment rate', ' points'], ['New loans', 'New household loans', '%'],
  ['Investment', 'Firm investment', '%'], ['Prices', 'Price level', '%'], ['Bank capital', 'Bank capital ratio', ' points']];
$('tabs').innerHTML = METRICS.map((m, i) => `<button type="button" data-i="${i}">${m[0]}</button>`).join('');
$('tabs').addEventListener('click', e => { if (e.target.dataset.i) { metric = +e.target.dataset.i; chart(); } });
let scaleX = null;
function chart() {
  const svg = $('chart'), w = svg.clientWidth, h = 360, L = 58, R = 16, T = 14, B = 34, [, name, unit] = METRICS[metric];
  document.querySelectorAll('#tabs button').forEach((b, i) => b.setAttribute('aria-pressed', i === metric));
  const all = E.effect.flat().map(r => r[metric]); let lo = Math.min(0, ...all), hi = Math.max(0, ...all);
  const raw = (hi - lo) / 5, p = 10 ** Math.floor(Math.log10(raw)), step = [1, 2, 5, 10].map(k => k * p).find(k => k >= raw);
  lo = Math.floor(lo / step) * step; hi = Math.ceil(hi / step) * step;
  const x = m => L + (w - L - R) * m / (M - 1), y = v => T + (h - T - B) * (hi - v) / (hi - lo), dec = Math.max(0, -Math.floor(Math.log10(step)));
  const v = E.effect[rate].map(r => r[metric]), e = E.error[rate].map(r => r[metric]); let s = '';
  for (let k = lo; k <= hi + step / 2; k += step) s += `<line x1="${L}" x2="${w - R}" y1="${y(k)}" y2="${y(k)}" stroke="var(--line)" stroke-width="${Math.abs(k) < step / 2 ? 0 : 1}"/><text x="${L - 8}" y="${y(k) + 5}" text-anchor="end">${sign(k, dec)}${unit === '%' ? '%' : ''}</text>`;
  s += `<line x1="${L}" x2="${w - R}" y1="${y(0)}" y2="${y(0)}" stroke="var(--bar)" stroke-width="2"/>`;
  [0, 11, 23, 35].forEach(m => s += `<text x="${x(m)}" y="${h - 8}" text-anchor="${m ? m === 35 ? 'end' : 'middle' : 'start'}">Month ${m + 1}</text>`);
  s += `<path d="M${v.map((q, m) => `${x(m)},${y(q + e[m])}`).join('L')}L${v.map((q, m) => `${x(m)},${y(q - e[m])}`).reverse().join('L')}Z" fill="var(--change)" opacity=".2"/>`;
  s += `<path d="M${v.map((q, m) => `${x(m)},${y(q)}`).join('L')}" fill="none" stroke="var(--change)" stroke-width="2.5"/>`;
  const up = v[M - 1] >= 0 && rate !== CALM;
  s += `<text class="n" x="${w - R}" y="${y(0) + (up ? 20 : -9)}" text-anchor="end">Rate stays at 5.5%</text><g id="hover"></g>`;
  svg.innerHTML = s; scaleX = { L, R, w, x, y, v, e, unit };
  $('chartTitle').textContent = `${name}: change caused by moving the rate to ${E.rates[rate].toFixed(1)}%${unit === '%' ? '' : ', in percentage points'}`;
}
$('chart').addEventListener('pointermove', ev => {
  const s = scaleX, r = $('chart').getBoundingClientRect(), m = Math.max(0, Math.min(M - 1, Math.round((ev.clientX - r.left - s.L) / (s.w - s.L - s.R) * (M - 1)))), t = $('tip');
  $('hover').innerHTML = `<line x1="${s.x(m)}" x2="${s.x(m)}" y1="14" y2="326" stroke="var(--soft)"/><circle cx="${s.x(m)}" cy="${s.y(s.v[m])}" r="5" fill="var(--change)" stroke="var(--bg)" stroke-width="2"/>`;
  t.hidden = false; t.textContent = `Month ${m + 1}: ${sign(s.v[m], 2)}${s.unit} (±${s.e[m].toFixed(2)})`;
  t.style.left = Math.max(0, Math.min(s.w - t.offsetWidth, s.x(m) + 12)) + 'px';
});
$('chart').addEventListener('pointerleave', () => { $('tip').hidden = true; $('hover').innerHTML = ''; });
$('table').innerHTML = `<caption class="small">Average change in year 2, against a rate that stays at 5.5%</caption><thead><tr><th>Repo rate</th>${METRICS.map(m => `<th>${m[0]}</th>`).join('')}</tr></thead><tbody>${E.rates.map((r, i) =>
  `<tr><th>${r.toFixed(1)}%</th>${E.year2[i].map((v, j) => `<td>${i === CALM ? '0' : sign(v, METRICS[j][2] === '%' ? 1 : 2) + (METRICS[j][2] === '%' ? '%' : ' pts')}</td>`).join('')}</tr>`).join('')}</tbody>`;

// ---------------------------------------------------------------- bars
function bars(el, rows, fmt, max, cls = '') {                      // rows: [label, value]; negatives grow left of zero
  const low = Math.min(0, ...rows.map(r => r[1])), span = max - low, z = -low / span * 80;
  el.innerHTML = rows.map(([l, v]) => { const w = Math.abs(v) / span * 80;
    return `<div class="row"><div>${l}</div><div class="track"><b class="${cls} ${v < 0 ? 'neg' : ''}" style="width:${w}%;margin-left:${v < 0 ? z - w : z}%"></b><span${v < 0 ? ` style="margin-left:${z - (z - w) - w}%"` : ''}>${fmt(v)}</span></div></div>`; }).join('');
}
function groups() {
  const g = E.groups[rate], top = Math.max(...E.groups.flat());
  bars($('groups'), g.map((v, i) => [i === 0 ? 'Poorest tenth' : i === 9 ? 'Richest tenth' : 'Group ' + (i + 1), v]), v => sign(v), top, 'c');
}
bars($('routes'), [['Smaller new loans', 7.5], ['Firms invest less', 3.4], ['Higher EMIs on old loans', 1.1], ['Savers earn more', -2.3], ['All together', 9.0]], v => sign(v) + '%', 9);
function credit() {
  const c = E.credit.curve[$('approve').value - 1], n = c.approved * 1000, s = Math.round(n * c.score), m = Math.round(n * c.model);
  $('approveOut').textContent = Math.round(n);
  bars($('credits'), [['Credit score only', s], ['Trained model', m]], v => v + ' default', 90);
  $('creditText').textContent = c.approved === 1 ? 'Approve everyone and there is nothing to choose, so both let in the same people.' : `The model approves as many people and lets in ${s - m} fewer who default.`;
}
$('approve').addEventListener('input', credit);

// ---------------------------------------------------------------- trust
$('checks').innerHTML = [['Growth after a brief one-point rate rise', '0.33 points lower', '0.40 points lower', 'Close'], ['Inflation after the same rise', '0.13 points lower', '0.25 points lower', 'Too weak, about half'],
  ['Unemployment in the calm world', '5.1%', '4.7%', 'Close'], ['Household debt, share of GDP', '44.6%', '45.5%', 'Close'], ['Bad loans at banks', '1.79%', '1.8%', 'Close, because it was tuned'],
  ['Every rupee accounted for each month', 'Yes', 'Yes', 'Pass'], ['Borrowers missing an EMI in a normal month', 'About 82 in 1,000', 'No figure found', 'Not checked']].map(r => `<tr>${r.map(c => `<td>${c}</td>`).join('')}</tr>`).join('');
const NAMES = { invest_reaction: 'How strongly firms react to loan cost', borrower_buffer: 'Savings borrowers keep', stabiliser: 'How hard government fights slumps', invest_months: 'How slowly firms change plans', profit_tax: 'Profit tax', capital_months: 'Machines firms need' };
$('guesses').innerHTML = E.guesses.filter(g => NAMES[g.parameter]).slice(0, 6).map(g => { const a = +g['missed at low'], b = +g['missed at high'], lo = Math.min(a, b), hi = Math.max(a, b);
  return `<div class="row"><div>${NAMES[g.parameter]}</div><div class="rg"><b style="left:${lo / 40 * 100}%;width:${(hi - lo) / 40 * 100}%"></b><span style="right:${100 - lo / 40 * 100 + 1.5}%">+${lo.toFixed(0)}%</span><span style="left:${hi / 40 * 100 + 1.5}%">+${hi.toFixed(0)}%</span></div></div>`; }).join('');
const size = n => n >= 1e6 ? n / 1e6 + ' million' : n.toLocaleString('en-IN');
$('sizes').innerHTML = E.sizes.map(s => `<div><strong>+${(+s.missed).toFixed(1)}%</strong>more households behind with ${size(+s.citizens)} citizens. ${s.runs > 1 ? `Average of ${s.runs} pairs of worlds` : 'One pair of worlds'}.</div>`).join('');
$('who').innerHTML = [['Citizens and households', 'Work, earn, borrow, shop and save. Households share one budget.'], ['Firms', 'Hire, set prices, invest and borrow. One for every 100 citizens.'], ['20 banks', 'Take deposits, lend to households and firms, and lend to each other.'], ['Fintech lenders and a credit bureau', 'Small unsecured loans and a score for each household. Used in the credit section only.'], ['Government', 'Taxes, spends, borrows and rescues failed banks.'], ['Reserve bank', 'Sets the repo rate, the one thing you change here.']].map(r => `<div><dt>${r[0]}</dt><dd>${r[1]}</dd></div>`).join('');

// ---------------------------------------------------------------- controls
function readout() {
  const v = E.year2[rate], e = E.year2_error[rate], r = E.rates[rate].toFixed(1);
  $('rateOut').textContent = r + '%'; $('rate').setAttribute('aria-valuetext', r + ' percent');
  $('headline').textContent = rate === CALM ? 'Nothing has changed, so both worlds are identical.' :
    `At ${r}%, ${Math.abs(v[0]).toFixed(0)}% ${v[0] > 0 ? 'more' : 'fewer'} households miss an EMI and unemployment is ${Math.abs(v[1]).toFixed(1)} points ${v[1] > 0 ? 'higher' : 'lower'}.`;
  $('sure').textContent = rate === CALM ? 'Move the slider to change the rate.' : `Average over year 2 in 24 pairs of worlds (EMI figure ±${e[0].toFixed(1)}). The map is one sample of 900, so its counts jump around more.`;
}
function setMonth(m) { month = m; $('month').value = m + 1; $('monthOut').textContent = m + 1; drawMap(); story(); }
const stop = () => { clearInterval(timer); timer = 0; $('play').textContent = 'Play'; };
$('rate').addEventListener('input', e => { rate = +e.target.value; readout(); drawMap(); story(); chart(); groups(); });
$('month').addEventListener('input', e => { stop(); setMonth(e.target.value - 1); });
$('play').addEventListener('click', () => {
  if (timer) return stop();
  if (month === M - 1) setMonth(0);
  $('play').textContent = 'Pause'; timer = setInterval(() => month < M - 1 ? setMonth(month + 1) : stop(), 350);
});
const redraw = () => { layout(); drawMap(); chart(); };
readout(); groups(); credit(); redraw(); $('pick').click();
let seen = innerWidth; const sizer = new ResizeObserver(() => { if (innerWidth !== seen || cv.clientWidth !== W || cv.clientHeight !== HT) { seen = innerWidth; redraw(); } }); sizer.observe(cv); sizer.observe($('chart'));
const themer = new MutationObserver(drawMap); themer.observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] });
matchMedia('(prefers-color-scheme: dark)').addEventListener('change', drawMap); document.fonts?.ready.then(drawMap);
}
