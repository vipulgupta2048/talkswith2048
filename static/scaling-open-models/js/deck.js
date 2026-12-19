/* Lights, Camera, Harness: a tiny, dependency-free slide engine.
   Slides are <section class="slide" id="..."> inside .stage.
   - .fragment elements reveal one click at a time (order: data-f, then document order)
   - <aside class="notes"> holds speaker notes
   - [data-a] elements animate each time their slide becomes active (see css/deck.css)
   Keys: Right/Space/PageDown next, Left/PageUp back, Home/End, N notes, S speaker window,
         M motion on/off, F fullscreen, B blank screen, ? help. Click the slide to advance.
   Slide changes use the View Transitions API (see TX below and the "slide transitions" block in css/deck.css): one style per
   act, mirrored when going back, instant when motion is off or the API is missing.
   Next stops at the last non-appendix slide (<section data-appendix>); End, the timeline and the hash still reach it.
   index.html?still shows the resting state of the opened slide: motion off, every fragment shown, no player bar
   (used by tools/shots.sh). */
(() => {
  const stage = document.querySelector('.stage');
  const slides = [...stage.querySelectorAll('section.slide')];
  const track = document.querySelector('.ui .track');
  const timeEl = document.querySelector('.ui .time');
  const notesPane = document.querySelector('.notes-pane');
  const body = document.body;
  let idx = 0, step = 0;           // current slide, fragments shown on it
  const startedAt = Date.now();
  const still = /[?&]still(=|&|$)/.test(location.search);
  if (still) body.classList.add('still');
  const lastMain = slides.reduce((m, s, n) => s.hasAttribute('data-appendix') ? m : n, 0);  // "next" stops here

  /* --- kinetic type: [data-split="words|chars"] wraps each word (or character) in a span with --c = its place.
     Child markup (.mark, <br>) is kept; the words stay inline-block + nowrap so line breaks do not move.
     chars mode loses kerning between letters (every letter becomes its own box): use it on short, tracked-out text. --- */
  const split = (el, mode) => {
    let n = 0;
    el.setAttribute('aria-label', el.textContent.replace(/\s+/g, ' ').trim());
    const walk = node => [...node.childNodes].forEach(ch => {
      if (ch.nodeType === 3) {
        const frag = document.createDocumentFragment();
        ch.textContent.split(/(\s+)/).forEach(tok => {
          if (!tok) return;
          if (/^\s+$/.test(tok)) { frag.append(tok); return; }
          const w = document.createElement('span');
          w.className = 'w'; w.setAttribute('aria-hidden', 'true');
          if (mode === 'chars') {
            [...tok].forEach(g => { const c = document.createElement('span'); c.className = 'c'; c.style.setProperty('--c', n++); c.textContent = g; w.append(c); });
          } else { w.classList.add('c'); w.style.setProperty('--c', n++); w.textContent = tok; }
          frag.append(w);
        });
        ch.replaceWith(frag);
      } else if (ch.nodeType === 1 && ch.tagName !== 'BR') walk(ch);
    });
    walk(el);
  };
  document.querySelectorAll('[data-split]').forEach(el => split(el, el.dataset.split));

  const frags = s => [...s.querySelectorAll('.fragment')]
    .map((el, n) => ({ el, k: Number(el.dataset.f ?? 1000 + n) }))
    .sort((a, b) => a.k - b.k);
  // fragments sharing a data-f value reveal together
  const groups = s => {
    const out = [];
    for (const f of frags(s)) {
      const last = out[out.length - 1];
      if (last && f.el.dataset.f !== undefined && last.k === f.k) last.els.push(f.el);
      else out.push({ k: f.k, els: [f.el] });
    }
    return out;
  };

  /* --- fit the 1920x1080 stage to the window --- */
  const fit = () => {
    const k = Math.min(innerWidth / 1920, innerHeight / 1080);
    stage.style.transform = `translate(-50%, -50%) scale(${k})`;
  };
  addEventListener('resize', fit); fit();

  /* --- timeline (one button per slide) --- */
  slides.forEach((s, n) => {
    const b = document.createElement('button');
    const t = s.dataset.title || s.id;
    if (s.hasAttribute('data-appendix')) b.classList.add('appendix');
    b.type = 'button'; b.title = `${n + 1}. ${t}`; b.setAttribute('aria-label', `Go to slide ${n + 1}: ${t}`);
    b.addEventListener('click', e => { e.stopPropagation(); go(n, 0); });
    track.appendChild(b);
  });

  /* --- broadcast to a speaker window, if one is open --- */
  let channel = null;
  try { channel = new BroadcastChannel('lch-deck'); } catch (e) { channel = null; }
  const notesOf = s => (s.querySelector('aside.notes')?.textContent || '').trim();

  const render = (restart) => {
    slides.forEach((s, n) => {
      if (n === idx) {
        if (restart) { s.classList.remove('is-active'); void s.offsetWidth; }
        s.classList.add('is-active');
      } else s.classList.remove('is-active');
    });
    const g = groups(slides[idx]);
    g.forEach((grp, n) => grp.els.forEach(el => el.classList.toggle('visible', n < step)));
    [...track.children].forEach((b, n) => {
      b.classList.toggle('past', n < idx); b.classList.toggle('now', n === idx);
      if (n === idx) b.setAttribute('aria-current', 'step'); else b.removeAttribute('aria-current');
    });
    const s = slides[idx];
    stage.dataset.act = s.dataset.act || '';   // lets css/deck.css key grain, vignette and the like off the act
    stage.dataset.slide = s.id;
    slides.forEach((o, n) => { if (n === idx) o.dataset.step = step; else delete o.dataset.step; });   // css can react to clicks (#time, #behind)
    notesPane.innerHTML = '';
    const h = document.createElement('h4');
    h.textContent = `${idx + 1} / ${slides.length}  ${s.dataset.title || s.id}`;
    notesPane.append(h, document.createTextNode(notesOf(s)));
    try { if (location.hash !== '#' + s.id) history.replaceState(null, '', '#' + s.id); } catch (e) {}
    if (channel) channel.postMessage({ idx, step, total: slides.length, title: s.dataset.title || s.id,
      notes: notesOf(s), next: idx < lastMain ? (slides[idx + 1].dataset.title || slides[idx + 1].id) : 'End' });
  };

  /* --- slide transitions ---
     TX picks a style from the later slide of the pair (so going back mirrors going forward): by slide id, else by act.
     fade: soft crossfade (Act I, epilogue)   push: directional push (Act II)   dip: through black   dissolve: slow crossfade (Act III)
     cut: hard cut, the slide supplies its own flash (Act IV)   iris: circle opens from data-iris="x,y" in stage px.
     hold = ms after the transition starts before the incoming slide's entrances run (body.vt-hold pauses them in css),
     so they never play hidden underneath. With motion off, or no startViewTransition, the slide just swaps. */
  const root = document.documentElement;
  const TX = {
    byAct: { 1: 'fade', 2: 'push', 3: 'dissolve', 4: 'cut', 5: 'fade' },
    byId: { act3: 'dip', reveal: 'iris' },
    hold: { fade: 200, push: 280, dip: 560, dissolve: 520, iris: 520, cut: 0 }
  };
  const txOf = s => TX.byId[s.id] || TX.byAct[s.dataset.act] || 'fade';
  let booted = false, vt = null, vtToken = 0, pending = 0;
  const swap = (from, to) => {
    if (!booted || !document.startViewTransition || body.classList.contains('no-motion')) { booted = true; render(true); return; }
    const later = slides[Math.max(from, to)], type = txOf(later);
    root.dataset.vt = type; root.dataset.dir = to > from ? 'fwd' : 'back';
    if (type === 'iris') {
      const [x, y] = (later.dataset.iris || '960,540').split(',').map(Number), k = Math.min(innerWidth / 1920, innerHeight / 1080);
      root.style.setProperty('--ix', (innerWidth / 2 + (x - 960) * k) + 'px'); root.style.setProperty('--iy', (innerHeight / 2 + (y - 540) * k) + 'px');
    }
    if (vt) { try { vt.skipTransition(); } catch (e) {} }      // rapid key presses: finish the running one at once
    const me = ++vtToken;
    body.classList.add('vt', 'vt-hold'); pending++;
    const done = () => { if (me !== vtToken) return; body.classList.remove('vt', 'vt-hold'); delete root.dataset.vt; delete root.dataset.dir; vt = null; };
    try {
      vt = document.startViewTransition(() => { pending = Math.max(0, pending - 1); render(true); });
    } catch (e) { pending = Math.max(0, pending - 1); done(); render(true); return; }
    const vtNow = vt;
    setTimeout(() => { if (me === vtToken && pending) { try { vtNow.skipTransition(); } catch (e) {} } }, 400);   // safety net: never leave the old slide up if a frame is not produced (hidden window)
    vt.ready.then(() => setTimeout(() => { if (me === vtToken) body.classList.remove('vt-hold'); }, TX.hold[type] ?? 300), () => { if (me === vtToken) body.classList.remove('vt-hold'); });
    vt.finished.then(done, done);
  };

  const go = (n, st = 0) => {
    n = Math.max(0, Math.min(slides.length - 1, n));
    const from = idx, changed = n !== from;
    idx = n; step = st === 'all' ? groups(slides[n]).length : st;
    if (!changed) { render(st === 0); return; }
    swap(from, n);
  };
  const next = () => (step < groups(slides[idx]).length) ? (step++, pending ? 0 : render(false)) : (idx < lastMain && go(idx + 1, 0));
  const prev = () => (step > 0) ? (step--, pending ? 0 : render(false)) : (idx > 0 && go(idx - 1, 'all'));

  /* --- input --- */
  addEventListener('keydown', e => {
    if (e.metaKey || e.ctrlKey || e.altKey) return;
    const k = e.key;
    if (['ArrowRight', 'ArrowDown', 'PageDown', ' ', 'Enter'].includes(k)) { e.preventDefault(); next(); }
    else if (['ArrowLeft', 'ArrowUp', 'PageUp', 'Backspace'].includes(k)) { e.preventDefault(); prev(); }
    else if (k === 'Home') go(0); else if (k === 'End') go(slides.length - 1, 'all');
    else if (k === 'n' || k === 'N') body.classList.toggle('show-notes');
    else if (k === 'm' || k === 'M') toggleMotion();
    else if (k === 'b' || k === 'B' || k === '.') body.classList.toggle('blank');
    else if (k === 'f' || k === 'F') toggleFull();
    else if (k === 's' || k === 'S') openSpeaker();
    else if (k === '?') body.classList.toggle('show-help');
  });
  document.querySelector('.viewport').addEventListener('click', next);
  let touchX = null;
  addEventListener('touchstart', e => { touchX = e.touches[0].clientX; }, { passive: true });
  addEventListener('touchend', e => { if (touchX === null) return; const dx = e.changedTouches[0].clientX - touchX;
    if (Math.abs(dx) > 50) (dx < 0 ? next : prev)(); touchX = null; });

  const bind = (sel, fn) => document.querySelector(sel)?.addEventListener('click', e => { e.stopPropagation(); fn(); });
  bind('[data-act=prev]', prev); bind('[data-act=next]', next);
  bind('[data-act=notes]', () => body.classList.toggle('show-notes'));
  bind('[data-act=motion]', () => toggleMotion());
  bind('[data-act=full]', () => toggleFull());

  /* motion follows the OS "reduce motion" setting until the presenter overrides it with M */
  let motionPref = null;
  try { motionPref = localStorage.getItem('lch-motion'); } catch (e) {}
  const osReduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const motionBtn = document.querySelector('[data-act=motion]');
  const setMotion = on => { body.classList.toggle('no-motion', !on); if (motionBtn) motionBtn.textContent = on ? 'Motion on' : 'Motion off'; };
  setMotion(still ? false : motionPref ? motionPref === 'on' : !osReduce);
  function toggleMotion() {
    const on = body.classList.contains('no-motion');
    setMotion(on); try { localStorage.setItem('lch-motion', on ? 'on' : 'off'); } catch (e) {}
    render(true);
  }
  function toggleFull() {
    /* requestFullscreen returns a promise: a refusal (embedded browser pane, no user gesture, iframe) used to vanish silently, so catch it and say what to press instead */
    const d = document, el = d.documentElement;
    const inFull = d.fullscreenElement || d.webkitFullscreenElement;
    const enter = el.requestFullscreen || el.webkitRequestFullscreen;
    const leave = d.exitFullscreen || d.webkitExitFullscreen;
    const hint = () => {
      let t = document.getElementById('full-hint');
      if (!t) {
        t = document.createElement('div'); t.id = 'full-hint';
        t.style.cssText = 'position:fixed;left:50%;bottom:64px;transform:translateX(-50%);z-index:99999;background:#1e1e1e;color:#fff;font:600 22px/1.3 system-ui,sans-serif;padding:14px 22px;border-radius:14px;box-shadow:0 6px 24px rgba(0,0,0,.35)';
        document.body.appendChild(t);
      }
      t.textContent = 'This browser blocked full screen. Mac: Ctrl+Cmd+F. Windows or Linux: F11.';
      t.style.display = 'block'; clearTimeout(t._h); t._h = setTimeout(() => { t.style.display = 'none'; }, 6000);
    };
    try {
      const res = inFull ? (leave && leave.call(d)) : (enter ? enter.call(el) : (hint(), null));
      if (res && res.catch) res.catch(hint);
    } catch (e) { hint(); }
  }
  function openSpeaker() {
    let w = null;
    try { w = window.open('', 'lch-speaker', 'width=760,height=640'); } catch (e) {}
    if (!w) { body.classList.add('show-notes'); return; }   // popups blocked: fall back to the notes pane
    w.document.write(`<!doctype html><title>Speaker view</title><meta charset="utf-8">
<style>body{font:20px/1.5 system-ui,sans-serif;background:#1e1e1e;color:#f4f4f0;margin:0;padding:28px}
h1{font-size:28px;margin:0 0 6px}.m{font:15px monospace;opacity:.7}#n{white-space:pre-wrap;margin-top:18px}#t{font:44px monospace;color:#ffd427}</style>
<div id="t">00:00</div><h1 id="h"></h1><div class="m" id="x"></div><div id="n"></div>
<script>const c=new BroadcastChannel('lch-deck');const s=${startedAt};
c.onmessage=e=>{const d=e.data;h.textContent=(d.idx+1)+' / '+d.total+'  '+d.title;x.textContent='Next: '+d.next+'  (step '+d.step+')';n.textContent=d.notes};
setInterval(()=>{const q=Math.floor((Date.now()-s)/1000);t.textContent=String(Math.floor(q/60)).padStart(2,'0')+':'+String(q%60).padStart(2,'0')},1000);<\/script>`);
    w.document.close(); setTimeout(() => render(false), 300);
  }

  /* hide the player bar while presenting */
  let idleTimer;
  const wake = () => { body.classList.remove('idle'); clearTimeout(idleTimer); idleTimer = setTimeout(() => body.classList.add('idle'), 2600); };
  addEventListener('mousemove', wake); wake();

  /* elapsed talk time */
  setInterval(() => {
    const q = Math.floor((Date.now() - startedAt) / 1000);
    timeEl.textContent = `${String(Math.floor(q / 60)).padStart(2, '0')}:${String(q % 60).padStart(2, '0')}  ${idx + 1}/${slides.length}`;
  }, 1000);

  /* dev only: index.html?live reloads the page when index.html, the CSS or this script change on disk (checked once a second).
     The talk never uses it: without ?live nothing below runs. */
  if (/[?&]live(=|&|$)/.test(location.search)) {
    const files = [location.pathname, 'css/deck.css', 'css/slides.css', 'js/deck.js'], seen = {};
    setInterval(() => files.forEach(f => fetch(f, { method: 'HEAD', cache: 'no-store' }).then(r => {
      const v = r.headers.get('last-modified') + '|' + r.headers.get('content-length');
      if (seen[f] && seen[f] !== v)   // the plain dev server lets the browser cache files heuristically: refresh the cache entries first
        Promise.all(files.map(g => fetch(g, { cache: 'reload' }))).then(() => location.reload());
      seen[f] = v;
    }).catch(() => {})), 1000);
  }

  /* start on the slide named in the address, if any */
  const fromHash = slides.findIndex(s => '#' + s.id === location.hash);
  addEventListener('hashchange', () => { const n = slides.findIndex(s => '#' + s.id === location.hash); if (n >= 0 && n !== idx) go(n); });
  /* wait for the bundled fonts (fonts/fonts.css) so the first slide never shows fallback type; a short timeout means a failure cannot hang the deck */
  const fontsReady = (document.fonts && document.fonts.load)
    ? Promise.race([
        Promise.all([document.fonts.load('800 40px Figtree'), document.fonts.load('400 28px "Roboto Mono"'), document.fonts.ready]),
        new Promise(r => setTimeout(r, 1500))
      ]).catch(() => {})
    : Promise.resolve();
  fontsReady.then(() => { go(fromHash >= 0 ? fromHash : 0, still ? 'all' : 0); booted = true; });
})();
