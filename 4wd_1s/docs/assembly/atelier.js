/* Workshop page: mission cards, progress, and one small simulator per robot feature. */
{
const K = window.KIDS, N = K.meta.length, VIEW = [38, -4, 189, 178];
const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
const store = (k, v) => { k = 'neo-microbit-' + k; try { if (v === undefined) return JSON.parse(localStorage.getItem(k)); localStorage.setItem(k, JSON.stringify(v)) } catch (e) { return null } };
const LANGS = Object.keys(K.ui), NAMES = {fr: 'FR', en: 'EN', ar: 'عربي'};
let lang = new URLSearchParams(location.search).get('lang') || store('lang'); if (!K.ui[lang]) lang = LANGS[0];
let cur = 0, stopFx = () => {}, sayTimer = 0;
const done = new Set(store('done') || []);
const T = (k, v = {}) => String(K.ui[lang][k] ?? k).replace(/\{(\w+)\}/g, (_, x) => v[x]);
const M = i => ({...K.meta[i], ...K.T[lang][i]});

/* ---------- robot state drawn on the board ---------- */
const IMG = {heart: '09090:99999:99999:09990:00900', happy: '00000:09090:00000:90009:09990', asleep: '00000:99099:00000:09990:00000',
  surprised: '09090:00000:00900:09090:00900', off: '00000:00000:00000:00000:00000'};
function px(x, y, on) { const e = grid[`${x}${y}`]; if (e) e.setAttribute('fill', on ? '#ff3b30' : '#4a1d1d') }
const show = n => IMG[n].split(':').forEach((r, y) => [...r].forEach((c, x) => px(4 - x, 4 - y, +c))); /* pictures upright for the reader; the real screen is read from the front */
function led(i, c) { /* c: css colour or null */
  if (lens[i]) lens[i].setAttribute('fill', c || '#fff9d6');
  if (glow[i]) { glow[i].setAttribute('fill', c || '#fff'); glow[i].setAttribute('opacity', c ? .38 : 0) } }
const leds = f => { for (let i = 0; i < 40; i++) led(i, f(i)) };
const WC = ['#ff3b30', '#21d366', '#3f7cff', '#ffd400'];
function look(dx, dy) { document.querySelectorAll('.pupil').forEach((e, k) => { e.setAttribute('cx', EYES[k][0] + dx * 2.8); e.setAttribute('cy', EYES[k][1] - 1 + dy * 2) }) }
function roll(l, r) { /* wheels: -1, 0, 1 */
  $('rolls').innerHTML = Object.entries(WHEELS).map(([n, [x, y]]) => { const v = n[1] === 'L' ? l : r; if (!v) return '';
    return `<g transform="translate(${x} ${y}) scale(1 ${v})"><g class="roll" fill="none" stroke="${v > 0 ? '#21d366' : '#ff6b4a'}" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"><path d="M-6 14l6 -6 6 6M-6 4l6 -6 6 6M-6 -6l6 -6 6 6"/></g></g>` }).join('') }
const arms = (l, r) => { $('armL').setAttribute('transform', `translate(73.8 80) rotate(${l - 90})`); $('armR').setAttribute('transform', `translate(191 80) rotate(${r - 90})`) };
const read = t => { $('read').firstElementChild.textContent = t };
function rest() { /* everything off */
  show('off'); leds(() => null); look(0, 0); roll(0, 0); arms(90, 90); read(''); $('fx').innerHTML = '';
  $('stage').classList.remove('night'); $('arena').style.display = 'none'; $('flip').style.cssText = ''; view(VIEW) }
let vbNow = VIEW, vbGoal = null;
function view(v) {
  const from = vbNow, t0 = performance.now(), goal = vbGoal = v, svg = $('board');
  const set = b => { vbNow = b; svg.setAttribute('viewBox', b.map(n => n.toFixed(2)).join(' ')) };
  if (reduce || from === v) return set(v);
  const tick = now => { if (vbGoal !== goal) return; const t = Math.min(1, (now - t0) / 700), e = 1 - (1 - t) ** 3;
    set(from.map((f, k) => f + (v[k] - f) * e)); if (t < 1) requestAnimationFrame(tick); else set(v) };
  requestAnimationFrame(tick);
}

/* ---------- small helpers for the controls ---------- */
const btn = (id, t, on) => `<button class="btn${on ? ' on' : ''}" data-a="${id}">${esc(t)}</button>`;
const rng = (id, t, a, b, v) => `<label class="rng"><span>${esc(t)}</span><input type="range" id="${id}" min="${a}" max="${b}" value="${v}"><output id="${id}o"></output></label>`;
const on = (f) => { $('ctlb').onclick = e => { const b = e.target.closest('[data-a]'); if (b) f(b.dataset.a, b) } };
const slide = f => { $('ctlb').oninput = f; f() };
const mark = a => $('ctlb').querySelectorAll('[data-a]').forEach(b => b.classList.toggle('on', b.dataset.a === a));
const wait = ms => new Promise(r => setTimeout(r, ms));
let audio;
function tone(ms) { try { audio = audio || new AudioContext(); const o = audio.createOscillator(), g = audio.createGain(); o.frequency.value = 2300; o.type = 'square'; g.gain.value = .04;
  o.connect(g).connect(audio.destination); o.start(); o.stop(audio.currentTime + ms / 1000) } catch (e) { /* no sound: the rings still show the beeps */ } }
const ringAt = (x, y, r = 8) => `<circle class="ring" cx="${x}" cy="${y}" r="${r}"/>`;
const MORSE = {A: '.-', B: '-...', C: '-.-.', D: '-..', E: '.', F: '..-.', G: '--.', H: '....', I: '..', J: '.---', K: '-.-', L: '.-..', M: '--', N: '-.', O: '---',
  P: '.--.', Q: '--.-', R: '.-.', S: '...', T: '-', U: '..-', V: '...-', W: '.--', X: '-..-', Y: '-.--', Z: '--..'};

/* ---------- one simulator per feature: draws its controls, returns its stop function ---------- */
const FX = {
  tour() {
    const spots = K.tour[lang];
    $('fx').innerHTML = spots.map(([x, y], i) => `<g class="spot" data-i="${i}" tabindex="0" role="button" aria-label="${esc(spots[i][2])}"><circle cx="${x}" cy="${y}" r="5"/><text x="${x}" y="${y + .4}">${i + 1}</text></g>`).join('');
    const open = i => { const s = spots[i];
      $('fx').querySelectorAll('.spot').forEach(g => g.classList.toggle('on', +g.dataset.i === i));
      $('ctlb').innerHTML = `<div class="tourc"><b>${i + 1}. ${esc(s[2])}</b><p>${esc(s[3])}</p>${btn('go', T('goto', {i: s[4]}))}</div>`;
      on(() => go(s[4] - 1)) };
    $('fx').onclick = e => { const g = e.target.closest('.spot'); if (g) open(+g.dataset.i) };
    $('fx').onkeydown = e => { const g = e.target.closest('.spot'); if (g && (e.key === 'Enter' || e.key === ' ')) { e.preventDefault(); open(+g.dataset.i) } };
    leds(i => WC[i / 10 | 0]); show('happy'); open(0);
    return () => { $('fx').onclick = $('fx').onkeydown = null };
  },
  i2c() {
    let live = true, busy = false;
    $('ctlb').innerHTML = `<div class="row">${btn('run', T('i2c'))}</div>`;
    const run = async () => { if (busy) return; busy = true; show('off'); read('');
      for (const [r, a] of [['U7', '20'], ['U6', '40'], ['U5', '48'], ['U10', '71']]) { if (!live) return;
        const [x, y] = centre(P[r]);
        $('fx').insertAdjacentHTML('beforeend', ringAt(x, y) + `<rect x="${x - 7}" y="${y - 12}" width="14" height="7" rx="2" fill="#ffd400" stroke="#1d1a2b" stroke-width=".5"/><text class="lab" x="${x}" y="${y - 8.2}">0x${a}</text>`);
        read(`${r} : 0x${a}`); await wait(750) }
      if (!live) return; show('heart'); read(T('allHere')); busy = false };
    on(() => { if (!busy) { $('fx').innerHTML = ''; run() } }); run();
    return () => { live = false };
  },
  pix() {
    let t = 0, timer = 0;
    $('ctlb').innerHTML = `<div class="row">${['perWheel', 'rainbow', 'red', 'green', 'blue', 'off'].map(a => btn(a, T(a))).join('')}</div>`;
    const set = a => { clearInterval(timer); mark(a);
      if (a === 'rainbow') { const f = () => { leds(i => `hsl(${(i * 9 + t) % 360} 95% 55%)`); t += 12 }; f(); timer = setInterval(f, 70) }
      else leds(i => ({perWheel: WC[i / 10 | 0], red: WC[0], green: WC[1], blue: WC[2]}[a] || null)) };
    on(set); set('rainbow');
    return () => clearInterval(timer);
  },
  bump() {
    const B = {SW5: [4, 4], SW6: [0, 4], SW7: [4, 0], SW8: [0, 0], SW3: [1, 2], SW4: [3, 2]};
    $('ctlb').innerHTML = `<div class="row">${esc(T('bumpHint'))}</div>`;
    $('fx').innerHTML = Object.keys(B).map(r => { const [x, y] = centre(P[r]), big = P[r].bh > 8; return ringAt(x, y, 5) + `<rect class="hit" data-r="${r}" x="${x - (big ? 9 : 5)}" y="${y - (big ? 8 : 5)}" width="${big ? 18 : 10}" height="${big ? 16 : 10}" rx="3"/>` }).join('');
    const hit = (e, v) => { const h = e.target.closest('.hit'); if (!h) return; h.classList.toggle('on', v); px(...B[h.dataset.r], v);
      if (v) read((K.ui[lang].parts || {})[h.dataset.r] || P[h.dataset.r].val.replace('bumper ', '')) };
    const f = $('fx'); f.onpointerdown = e => hit(e, 1);
    const up = () => setTimeout(() => f.querySelectorAll('.hit.on').forEach(h => { h.classList.remove('on'); px(...B[h.dataset.r], 0) }), 250);
    addEventListener('pointerup', up);
    return () => { f.onpointerdown = null; removeEventListener('pointerup', up) };
  },
  buzz() {
    let live = true, busy = false;
    $('ctlb').innerHTML = `<div class="row"><label>${esc(T('word'))} <input type="text" id="word" maxlength="10" value="NEO" autocomplete="off" spellcheck="false"></label>${btn('play', T('play'))}</div>`;
    on(async () => { if (busy) return; busy = true; const [x, y] = centre(P.BZ1), U = 120;
      const w = $('word').value.toUpperCase().normalize('NFD').replace(/[^A-Z]/g, '') || 'NEO'; let out = '';
      for (const l of w) { out += (out ? '   ' : '') + l + ' ';
        for (const c of MORSE[l]) { if (!live) return; const ms = c === '.' ? U : 3 * U; out += c === '.' ? '·' : '−'; read(out.slice(-26)); tone(ms);
          $('fx').innerHTML = `<circle cx="${x}" cy="${y}" r="10" fill="#ffd400aa" stroke="#1d1a2b"/>`; await wait(ms); if (!live) return; $('fx').innerHTML = ''; await wait(U) }
        await wait(2 * U) }
      busy = false });
    show('asleep');
    return () => { live = false };
  },
  eyes() {
    view([88, -4, 89, 84]);
    $('ctlb').innerHTML = rng('ex', T('lookX'), -100, 100, 0) + rng('ey', T('lookY'), -100, 100, 0);
    $('ctlb').querySelectorAll('output').forEach(o => o.remove());
    let idle = setInterval(() => look(Math.random() * 2 - 1, Math.random() * 2 - 1), 1100);
    $('ctlb').oninput = () => { clearInterval(idle); look($('ex').value / 100, -$('ey').value / 100) };
    return () => clearInterval(idle);
  },
  dist() {
    view([48, -92, 169, 178]);
    $('ctlb').innerHTML = rng('cm', T('hand'), 3, 60, 35);
    slide(() => { const d = +$('cm').value, y = 4 - d * 1.35, b = Math.max(0, 5 - (d / 10 | 0));
      const cm = `${d} ${T('cm')}`; $('cmo').textContent = cm; read(cm);
      $('fx').innerHTML = `<path d="M132.4 34L${132.4 - 6 - d * .3} ${y}H${132.4 + 6 + d * .3}Z" fill="#ff3b30" opacity=".28"/><path d="M118 ${y - 14}q0 -5 4 -5h21q4 0 4 5v12q0 4 -4 4h-21q-4 0 -4 -4z" fill="#f2c29b" stroke="#1d1a2b" stroke-width="1.2"/>` +
        [123.5, 129.5, 135.5, 141.5].map(x => `<rect x="${x - 2.4}" y="${y - 34}" width="4.8" height="19" rx="2.4" fill="#f2c29b" stroke="#1d1a2b" stroke-width="1.2"/>`).join('');
      for (let r = 0; r < 5; r++) for (let x = 0; x < 5; x++) px(x, r, r < b) });
    return () => {};
  },
  light() {
    $('ctlb').innerHTML = rng('lu', T('lum'), 0, 100, 80);
    const [x, y] = centre(P.R43);
    slide(() => { const v = +$('lu').value, night = v < 30; $('luo').textContent = v + ' %'; read(T(night ? 'night' : 'day'));
      $('stage').classList.toggle('night', night); show(night ? 'asleep' : 'happy'); leds(() => night ? '#ffd9a0' : null);
      $('fx').innerHTML = `<rect x="-100" y="-100" width="500" height="500" fill="#060914" opacity="${(.72 * Math.max(0, 1 - v / 60)).toFixed(2)}" style="pointer-events:none"/>` + ringAt(x, y, 6);
      if (night) $('fx').insertAdjacentHTML('beforeend', CHAIN.map((r, i) => P[r].side === 'F' ? circ(...centre(P[r]), 3.4, '#ffd9a0', 'opacity=".8"') : '').join('')) });
    return () => {};
  },
  tilt() {
    $('ctlb').innerHTML = rng('tx', T('tiltX'), -45, 45, 0) + rng('ty', T('tiltY'), -45, 45, 0);
    const box = v => Math.max(0, Math.min(4, 2 + Math.round(v)));
    slide(() => { const a = +$('tx').value, b = +$('ty').value; $('txo').textContent = a + '°'; $('tyo').textContent = b + '°';
      $('flip').style.transform = `rotateY(${a}deg) rotateX(${b}deg) scale(.86)`; show('off');
      px(box(a / 18), box(-b / 18), 1) });
    return () => {};
  },
  servo() {
    let timer = 0;
    $('ctlb').innerHTML = rng('al', T('armL'), 0, 180, 90) + rng('ar', T('armR'), 0, 180, 90) + `<div class="row">${btn('wave', T('wave'))}</div>`;
    const set = () => { const l = +$('al').value, r = +$('ar').value; $('alo').textContent = l + '°'; $('aro').textContent = r + '°'; arms(l, r) };
    slide(() => { clearInterval(timer); set() });
    on(() => { clearInterval(timer); let k = 0; timer = setInterval(() => { const up = k % 2 === 0 && k < 6; $('al').value = up ? 150 : 90; $('ar').value = up ? 30 : 90; set(); if (k++ > 6) clearInterval(timer) }, 320) });
    return () => clearInterval(timer);
  },
  motor() {
    const go4 = {fwd: [1, 1], back: [-1, -1], left: [-1, 1], right: [1, -1], stop: [0, 0]};
    $('ctlb').innerHTML = `<div class="row">${Object.keys(go4).map(a => btn(a, T(a))).join('')}</div>`;
    const set = a => { mark(a); roll(...go4[a]); read(T(a)); show(a === 'stop' ? 'off' : 'happy') };
    on(set); set('fwd');
    return () => {};
  },
  auto() {
    let raf = 0;
    const W = 620, H = 440, boxes = [[40, 45, 95, 60], [470, 60, 90, 80], [250, 175, 100, 70], [60, 320, 120, 55], [455, 310, 100, 70]], S = .15;
    const ar = $('arena'), st = $('stage');
    ar.innerHTML = boxes.map(b => `<i style="left:${b[0] / W * 100}%;top:${b[1] / H * 100}%;width:${b[2] / W * 100}%;height:${b[3] / H * 100}%"></i>`).join('');
    $('ctlb').innerHTML = `<div class="row">${btn('demo', T('demo'))}${btn('stop', T('stop'))}</div>`;
    let x = 225, y = 370, a = 0, mode = 'go', left = 0, last = 0, turn = 1;
    const R = 54, blocked = (px_, py) => px_ < R || py < R || px_ > W - R || py > H - R ||
      boxes.some(b => Math.hypot(px_ - Math.max(b[0], Math.min(px_, b[0] + b[2])), py - Math.max(b[1], Math.min(py, b[1] + b[3]))) < R);
    const place = () => { $('flip').style.transform = `translate(${((x / W - .5) * st.clientWidth).toFixed(1)}px,${((y / H - .5) * st.clientHeight).toFixed(1)}px) rotate(${a.toFixed(3)}rad) scale(${S})` };
    const enter = (m, ms) => { if (mode !== m) { mode = m; left = ms;
      const c = {go: '#21d366', back: '#ff3b30', turn: '#ff3b30', wait: '#3f7cff'}[m]; leds(() => c);
      read(T({go: 'free', wait: 'wait'}[m] || 'obst')) } };
    const step = now => { const dt = Math.min(50, now - last || 16); last = now;
      const dx = Math.sin(a), dy = -Math.cos(a), v = .085 * dt;
      if (mode === 'go') { if (blocked(x + dx * 14, y + dy * 14)) enter('back', 420); else { x += dx * v; y += dy * v } }
      else if (mode === 'back') { if (!blocked(x - dx * 4, y - dy * 4)) { x -= dx * v * .6; y -= dy * v * .6 } if ((left -= dt) < 0) { turn = Math.random() < .5 ? -1 : 1; enter('turn', 450 + Math.random() * 500) } }
      else if (mode === 'turn') { a += turn * .0032 * dt; if ((left -= dt) < 0) enter('go', 0) }
      place(); raf = requestAnimationFrame(step) };
    const begin = () => { cancelAnimationFrame(raf); last = 0; mode = ''; enter('go', 0); raf = requestAnimationFrame(step) };
    const halt = () => { cancelAnimationFrame(raf); mode = ''; enter('wait', 0) };
    ar.style.display = 'block'; $('flip').style.transition = 'none'; place(); show('happy');
    on(b => b === 'demo' ? begin() : halt()); reduce ? halt() : begin();
    return () => { cancelAnimationFrame(raf); ar.innerHTML = '' };
  },
};

/* ---------- mission card ---------- */
function paint(src) { /* light syntax colours */
  return esc(src).replace(/(#[^\n]*)|(b?&#39;(?:(?!&#39;).)*&#39;)|\b(from|import|def|return|while|for|in|if|elif|else|not|and|or|pass|try|except|True|False)\b/g,
    (m, c, s, k) => c && !/^#\d/.test(c) ? `<i># <bdi>${c.replace(/^# ?/, '')}</bdi></i>` : s ? `<u>${s}</u>` : k ? `<b>${k}</b>` : m);
}
const source = m => K.source(m.code, lang);
function say(t) { clearInterval(sayTimer); const el = $('say'); if (reduce) { el.textContent = t; return }
  let k = 0; el.textContent = ''; sayTimer = setInterval(() => { k += 3; el.textContent = t.slice(0, k); if (k >= t.length) clearInterval(sayTimer) }, 24) }
const list = (id, a) => { $(id).innerHTML = a.map(t => `<li>${esc(t)}</li>`).join('') };
function card(i) {
  const m = M(i);
  $('kick').textContent = T('mission', {i: i + 1, n: N}); $('mt').textContent = m.t; $('ms').textContent = m.s;
  $('lvl').innerHTML = `${esc(T('level'))} ` + [1, 2, 3].map(k => `<i class="${k <= m.level ? 'on' : ''}"></i>`).join('');
  $('adult').hidden = !m.adult; $('adult').textContent = T('adult');
  $('neo').classList.remove('happy'); say(m.say);
  list('how', m.how); list('care', m.care); list('todo', m.todo); $('fact').textContent = m.fact;
  $('codeb').hidden = !m.code; if (m.code) { $('code').innerHTML = paint(source(m)); $('code').scrollTop = 0 }
  $('copy').textContent = T('copy'); doneBtn();
}
function doneBtn() { const d = done.has(cur); $('done').textContent = d ? T('undo') : T('complete'); $('done').className = 'btn ' + (d ? 'ghost' : 'ok') }
function progress() {
  $('ptxt').textContent = T('done', {n: done.size, m: N}); $('pbar').style.width = (100 * done.size / N) + '%';
  $('map').innerHTML = K.meta.map((m, i) => { const t = K.T[lang][i].t; return `<button class="${done.has(i) ? 'done' : ''}${i === cur ? ' cur' : ''}" data-i="${i}" title="${esc(t)}" aria-label="${esc(T('mission', {i: i + 1, n: N}) + ' · ' + t)}"${i === cur ? ' aria-current="step"' : ''}>${i + 1}</button>` }).join('');
  const b = $('map').querySelector('.cur'); if (b) $('map').scrollTo({left: b.offsetLeft - $('map').clientWidth / 2 + 23, behavior: reduce ? 'auto' : 'smooth'});
}
function confetti() {
  if (reduce) return;
  const box = $('confetti'), cs = ['#ff6b4a', '#ffc93c', '#2ec4a0', '#3fa7f5', '#7b5cff', '#ff6bd6'];
  for (let k = 0; k < 90; k++) { const i = document.createElement('i'); i.style.left = Math.random() * 100 + 'vw'; i.style.background = cs[k % cs.length]; box.appendChild(i);
    i.animate([{transform: 'translate(0,0) rotate(0)'}, {transform: `translate(${(Math.random() - .5) * 200}px,${innerHeight + 40}px) rotate(${Math.random() * 900}deg)`}],
      {duration: 1800 + Math.random() * 1400, delay: Math.random() * 400, easing: 'cubic-bezier(.2,.6,.4,1)'}).onfinish = () => i.remove() }
}
function go(i) {
  cur = Math.max(0, Math.min(N - 1, i)); history.replaceState(null, '', '#mission-' + (cur + 1));
  card(cur); progress(); $('mnum').textContent = cur + 1;
  $('prev').disabled = cur === 0; $('next').disabled = cur === N - 1;
  if (!D) return;
  stopFx(); stopFx = () => {}; $('ctlb').onclick = $('ctlb').oninput = null; $('ctlb').innerHTML = ''; rest();
  stopFx = FX[K.meta[cur].fx]() || (() => {});
}
function applyLang(l) {
  lang = K.ui[l] ? l : LANGS[0]; store('lang', lang);
  const de = document.documentElement; de.lang = lang; de.dir = lang === 'ar' ? 'rtl' : 'ltr';
  $('lang').hidden = LANGS.length < 2; $('lang').innerHTML = LANGS.map(k => `<button data-v="${k}" lang="${k}" class="${k === lang ? 'on' : ''}">${NAMES[k]}</button>`).join('');
  document.title = T('title');
  Object.entries({h1: 'title', hsub: 'sub', honest: 'honest', neot: 'neo', howt: 'how', caret: 'care', factt: 'fact', todot: 'todo', codet: 'code', save: 'save', tryt: 'try', sim: 'sim', sendt: 'sendT', info: 'info'})
    .forEach(([id, k]) => { $(id).textContent = T(k) });
  $('board').setAttribute('aria-label', T('board'));
  const rtl = lang === 'ar'; $('prev').textContent = (rtl ? '→ ' : '← ') + T('prev'); $('next').textContent = T('next') + (rtl ? ' ←' : ' →');
  $('sendl').innerHTML = K.ui[lang].send.map(([a, b]) => `<li class="card"><b>${esc(a)}</b><p>${esc(b)}</p></li>`).join('');
  go(cur);
}

$('lang').addEventListener('click', e => { const b = e.target.closest('button'); if (b) applyLang(b.dataset.v) });
$('map').addEventListener('click', e => { const b = e.target.closest('button'); if (b) go(+b.dataset.i) });
$('prev').onclick = () => go(cur - 1); $('next').onclick = () => go(cur + 1);
$('done').onclick = () => { const add = !done.has(cur);
  if (add) { done.add(cur); confetti(); const n = $('neo'); n.classList.remove('happy'); void n.getBBox(); n.classList.add('happy'); say(T(done.size === N ? 'allDone' : 'bravo')) } else done.delete(cur);
  store('done', [...done]); doneBtn(); progress() };
$('copy').onclick = async () => { const s = source(M(cur));
  try { await navigator.clipboard.writeText(s) } catch (e) { const t = document.createElement('textarea'); t.value = s; document.body.append(t); t.select(); document.execCommand('copy'); t.remove() }
  $('copy').textContent = T('copied'); setTimeout(() => { $('copy').textContent = T('copy') }, 1500) };
$('save').onclick = () => { const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([source(M(cur))], {type: 'text/x-python'})); a.download = `neo_mission_${cur + 1}.py`; a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 1000) };
addEventListener('keydown', e => { if (e.target.closest('input,textarea,pre') || e.altKey || e.ctrlKey || e.metaKey) return;
  const rtl = lang === 'ar'; if (e.key === (rtl ? 'ArrowLeft' : 'ArrowRight')) go(cur + 1); else if (e.key === (rtl ? 'ArrowRight' : 'ArrowLeft')) go(cur - 1) });
const fromHash = () => { const m = /^#mission-(\d+)$/.exec(location.hash); return m ? Math.max(0, Math.min(N - 1, +m[1] - 1)) : null };
addEventListener('hashchange', () => { const h = fromHash(); if (h !== null && h !== cur) go(h) });

cur = fromHash() ?? 0;
if (window.BOARD) {
  D = window.BOARD; D.parts.forEach(p => P[p.ref] = p); buildRobot(); $('load').remove();
  flattenRobot(innerWidth < 700 ? 7 : 11).catch(() => { /* keeps the drawing as shapes */ });
} else $('load').textContent = T('loadErr') + 'board.js';
applyLang(lang);
}
