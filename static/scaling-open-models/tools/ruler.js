/* Ruler: a dev-only layout harness for this deck. Plain JS, no dependencies, no network.
   Loaded only when the address has ?ruler (see the loader at the end of tools/page.py).
   Nothing here edits slide markup: the overlay lives in its own elements on <body>.

   ruler.audit(opts)   walks all slides at their end state, resolves to { findings, summary, balance }
   ruler.toggle()      overlay on/off (key R): stage rulers, center lines, 128/1792 margins,
                       the 48px panel inset, flagged elements of the current slide, hover readout
   ruler.opts          tolerances in stage px (see DEFAULTS), change them and audit again

   Measuring text: "box" is the CSS line box (a Range over the text nodes, which is what flex and
   text-align center). "ink" is the real glyph outline from canvas measureText. "optical" is the
   ink from the top of the glyphs to the baseline, ignoring descenders, which is how the eye
   centers a word. SVG ink is the geometry bbox of every visible shape plus half its stroke. */
(() => {
  'use strict';
  if (window.ruler) return;

  const W = 1920, H = 1080, ML = 128, MR = 1792, PANEL = 48;
  const DEFAULTS = {
    tol: 1,          // hard geometry: boxes, CSS centering
    textTol: 2,      // anything involving a text line box
    inkTol: 4,       // optical offset of glyphs before it is worth reporting
    nearMax: 12,     // "almost aligned" window: differences in (tol, nearMax] are flagged
    spacingTol: 2,   // allowed spread of gaps in a row or column
    softTol: 6,      // label against a region centroid (Venn lunes): a judgment call, so looser
    // ---- text and component checks (all in stage px unless noted)
    clipTol: 2,      // ink may poke this far past a clipping ancestor before it counts as cut
    collideTol: 1.5, // ink of two things may overlap by this much (antialiasing, ink box slop)
    occludeMin: 1,   // sample points (5 per letter) that must be painted over to report occlusion
    overlapTol: 6,   // sibling components may share this much of an edge before it is a partial overlap
    edgeMin: 6,      // text ink closer than this to the inside of its own box is "tight"
    minFont: 22,     // smallest text for a projected 1920 stage
    minContrast: 4.5,      // WCAG ratio for normal text
    minContrastLarge: 3,   // ratio for text at or above largeFont
    largeFont: 36,
    orphanRatio: 0.5,// a one word last line shorter than this share of the widest line is an orphan
    panelInset: 48,  // px from the slide edge to the rounded panel frame
    panelStroke: 3,  // its border width
    overlayBleed: 20,// px added around a [data-overlay] box for its tape and shadow before it is tested against the slide frame and protected elements
  };
  const CHROME = '.panel, .act, .rec, .no, .tc, .perf, .sweep';
  const COMP = '.ab, .box, .tile, .card, .step, .code, .diff, .ctx, .strip, .qr, .keycap, .label, .roll, .panel, .perf';
  const STATE_CLS = /^(ab|fragment|visible|press|blue|green|yellow|red|ink|dash|f-.*|d\d)$/;

  const stage = document.querySelector('.stage');
  const slides = [...stage.querySelectorAll('section.slide')];
  const opts = { ...DEFAULTS };
  let K = 1, OX = 0, OY = 0, last = null, partnerLog = [];

  /* ---------------------------------------------------------------- geometry */
  const r1 = n => Math.round(n * 10) / 10;
  const px = n => `${Math.round(n)}px`;
  const B = (l, t, r, b) => ({ l, t, r, b });
  const cxOf = b => (b.l + b.r) / 2, cyOf = b => (b.t + b.b) / 2;
  const wOf = b => b.r - b.l, hOf = b => b.b - b.t;
  const join = (a, b) => (!a ? b : !b ? a : B(Math.min(a.l, b.l), Math.min(a.t, b.t), Math.max(a.r, b.r), Math.max(a.b, b.b)));
  const rb = b => b && B(r1(b.l), r1(b.t), r1(b.r), r1(b.b));
  const syncScale = () => { const r = stage.getBoundingClientRect(); K = r.width / W; OX = r.left; OY = r.top; };
  const fromClient = r => B((r.left - OX) / K, (r.top - OY) / K, (r.right - OX) / K, (r.bottom - OY) / K);
  const rectOf = el => fromClient(el.getBoundingClientRect());
  const pt = (x, y) => ({ x: (x - OX) / K, y: (y - OY) / K });
  const mapPt = (m, x, y) => pt(m.a * x + m.c * y + m.e, m.b * x + m.d * y + m.f);

  const shown = (el, stop) => {
    for (let n = el; n && n !== stop && n.nodeType === 1 && !n.matches('section.slide'); n = n.parentElement) {
      const cs = getComputedStyle(n);
      if (cs.display === 'none' || cs.opacity === '0') return false;
    }
    return true;
  };
  const isSolid = cs => !/rgba\(0, 0, 0, 0\)|transparent/.test(cs.backgroundColor) || cs.backgroundImage !== 'none' ||
    parseFloat(cs.borderTopWidth) > 0 || parseFloat(cs.borderLeftWidth) > 0;

  function describe(el) {
    if (!el || !el.tagName) return '?';
    const tag = el.tagName.toLowerCase();
    const cls = [...el.classList].filter(c => !/^(ab|fragment|visible)$/.test(c)).map(c => '.' + c).join('');
    let t = (el.textContent || '').replace(/\s+/g, ' ').trim();
    const use = !t && el.querySelector && el.querySelector('use');
    if (use) t = 'icon ' + (use.getAttribute('href') || '').replace('#i-', '');
    if (t.length > 30) t = t.slice(0, 29) + '...';
    if (!t && tag === 'svg') { const b = rectOf(el); return `svg ${Math.round(wOf(b))}x${Math.round(hOf(b))} at ${Math.round(b.l)},${Math.round(b.t)}`; }
    return `${tag}${cls}${t ? ` "${t}"` : ''}`;
  }

  /* ---------------------------------------------------------------- text and svg ink */
  const cv = document.createElement('canvas').getContext('2d');
  const WS = /[ \t\n\r\f]/;

  // One entry per rendered line of a text node: { text, box, ink, base, optical } in stage px.
  function textLines(node) {
    const el = node.parentElement, cs = getComputedStyle(el);
    const pre = /^pre|break-spaces/.test(cs.whiteSpace);
    const rg = document.createRange(), d = node.data, lines = [];
    let cur = null;
    for (let i = 0; i < d.length; i++) {
      if (d[i] === '\n' || (!pre && WS.test(d[i]))) continue;
      rg.setStart(node, i); rg.setEnd(node, i + 1);
      const rs = rg.getClientRects(); if (!rs.length) continue;
      const r = rs[0]; if (!r.width && !r.height) continue;
      const top = (r.top - OY) / K;
      if (cur && Math.abs(top - cur.top) < 2) cur.end = i + 1;
      else { cur = { start: i, end: i + 1, top }; lines.push(cur); }
    }
    cv.font = `${cs.fontStyle} ${cs.fontWeight} ${cs.fontSize} ${cs.fontFamily}`;
    try { cv.letterSpacing = cs.letterSpacing === 'normal' ? '0px' : cs.letterSpacing; } catch (e) { /* older engines */ }
    const stroke = (parseFloat(cs.webkitTextStrokeWidth) || 0) / 2;
    return lines.map(ln => {
      rg.setStart(node, ln.start); rg.setEnd(node, ln.end);
      const box = fromClient(rg.getBoundingClientRect());
      let s = d.slice(ln.start, ln.end);
      if (!pre) s = s.replace(/[ \t\n\r\f]+/g, ' ');
      if (cs.textTransform === 'uppercase') s = s.toUpperCase();
      const m = cv.measureText(s);
      const fa = m.fontBoundingBoxAscent, fd = m.fontBoundingBoxDescent;
      const base = box.t + (hOf(box) - (fa + fd)) / 2 + fa;
      const ink = B(box.l - m.actualBoundingBoxLeft - stroke, base - m.actualBoundingBoxAscent - stroke,
        box.l + m.actualBoundingBoxRight + stroke, base + m.actualBoundingBoxDescent + stroke);
      // the Range gives the font's content area; the line box (what layout centers) has the
      // line-height, with the same center (half-leading is split evenly above and below)
      const lh = parseFloat(cs.lineHeight);
      const lbox = isNaN(lh) ? box : B(box.l, cyOf(box) - lh / 2, box.r, cyOf(box) + lh / 2);
      return { text: s, box: lbox, area: box, ink, base, optical: B(ink.l, ink.t, ink.r, base), node, start: ln.start, end: ln.end };
    });
  }

  const SHAPES = 'path, rect, circle, ellipse, line, polyline, polygon, use';
  // Union of the drawn geometry of an svg (plus half stroke), ignoring SMIL-moving dots.
  function svgInk(svg) {
    let out = null;
    for (const s of svg.querySelectorAll(SHAPES)) {
      if (s.closest('defs, marker, symbol, clipPath, mask') || s.querySelector('animateMotion') || !shown(s, svg)) continue;
      const cs = getComputedStyle(s);
      if (cs.fill === 'none' && cs.stroke === 'none') continue;
      let bb; try { bb = s.getBBox(); } catch (e) { continue; }
      if (!bb.width && !bb.height) continue;
      const m = s.getScreenCTM(); if (!m) continue;
      const P = [[bb.x, bb.y], [bb.x + bb.width, bb.y], [bb.x, bb.y + bb.height], [bb.x + bb.width, bb.y + bb.height]].map(([x, y]) => mapPt(m, x, y));
      const sw = cs.stroke !== 'none' ? (parseFloat(cs.strokeWidth) || 0) * Math.hypot(m.a, m.b) / K / 2 : 0;
      out = join(out, B(Math.min(...P.map(p => p.x)) - sw, Math.min(...P.map(p => p.y)) - sw,
        Math.max(...P.map(p => p.x)) + sw, Math.max(...P.map(p => p.y)) + sw));
    }
    return out || rectOf(svg);
  }

  // What is drawn inside an element: text lines, svgs, and solid children (by their border box).
  // Absolutely positioned descendants are skipped: they are components of their own.
  function contentOf(root) {
    const res = { box: null, ink: null, optical: null, lines: [], parts: 0 };
    const add = (bx, ik, op) => { res.box = join(res.box, bx); res.ink = join(res.ink, ik); res.optical = join(res.optical, op); res.parts++; };
    const walk = n => {
      for (const c of n.childNodes) {
        if (c.nodeType === 3) {
          if (/^[ \t\n\r\f]*$/.test(c.data)) continue;
          for (const ln of textLines(c)) { res.lines.push(ln); add(ln.box, ln.ink, ln.optical); }
        } else if (c.nodeType === 1) {
          if (c.matches('aside, script, style')) continue;
          const cs = getComputedStyle(c);
          if (cs.display === 'none' || cs.opacity === '0' || cs.position === 'absolute' || cs.position === 'fixed') continue;
          if (c instanceof SVGSVGElement) { const ik = svgInk(c); add(rectOf(c), ik, ik); }
          else if (isSolid(cs) && !c.matches('.mark')) { const b = rectOf(c); add(b, b, b); }
          else walk(c);
        }
      }
    };
    walk(root);
    return res;
  }

  function comp(el) {
    const cs = getComputedStyle(el), box = rectOf(el);
    const c = { el, name: describe(el), box, cs, align: cs.textAlign };
    c.rotated = cs.transform !== 'none' && !/^matrix\(1, 0, 0, 1,/.test(cs.transform);
    if (el instanceof SVGSVGElement) { c.type = 'svg'; c.vb = svgInk(el); }
    else if (isSolid(cs)) { c.type = 'solid'; c.vb = box; }
    else {
      const ct = contentOf(el);
      if (ct.lines.length) { c.type = 'text'; c.content = ct; c.vb = B(ct.box.l, ct.optical.t, ct.box.r, ct.optical.b); }
      else if (ct.box) { c.type = 'group'; c.vb = ct.box; }
      else { c.type = 'solid'; c.vb = box; }
    }
    c.kind = el.matches(CHROME) ? 'chrome' : (wOf(box) >= 1800 || hOf(box) >= 1000) ? 'bleed' : el.matches('.title') ? 'title' : 'content';
    return c;
  }

  function components(slide) {
    const all = [...slide.querySelectorAll(COMP)].filter(el => !el.closest('aside, [data-overlay]') && shown(el));
    return all.filter(el => !all.some(o => o !== el && o.contains(el))).map(comp);
  }

  /* ---------------------------------------------------------------- findings */
  const WEIGHT = { fix: 1, metrics: 0.5, soft: 0.4, info: 0.15 };
  const dirWords = (dx, dy) => {
    const p = [];
    if (dx != null && Math.abs(dx) >= 0.5) p.push(`${r1(Math.abs(dx))}px ${dx > 0 ? 'right' : 'left'}`);
    if (dy != null && Math.abs(dy) >= 0.5) p.push(`${r1(Math.abs(dy))}px ${dy > 0 ? 'low' : 'high'}`);
    return p.join(', ');
  };

  // Turn "this element should move by delta" into an inline (or CSS) value change.
  function suggest(el, axis, delta) {
    if (!el || Math.abs(delta) < 0.5) return '';
    let t = el;
    const has = n => n.style && (axis === 'x' ? (n.style.left || n.style.right) : (n.style.top || n.style.bottom));
    while (t && !t.matches('section.slide') && !has(t)) t = t.parentElement;
    const who = t && t !== el && !t.matches('section.slide') ? `on ${describe(t)}: ` : '';
    if (!t || t.matches('section.slide')) {
      const cs = getComputedStyle(el);
      if (cs.position !== 'absolute') return `move ${axis} by ${r1(delta)}px`;
      t = el;
      const p = axis === 'x' ? (cs.left !== 'auto' ? 'left' : 'right') : (cs.top !== 'auto' ? 'top' : 'bottom');
      const v = parseFloat(cs[p]), nv = (p === 'right' || p === 'bottom') ? v - delta : v + delta;
      return `${p}: ${px(v)} (in CSS) should be ${px(nv)}`;
    }
    const s = t.style;
    const p = axis === 'x' ? (s.left ? 'left' : 'right') : (s.top ? 'top' : 'bottom');
    const v = parseFloat(s[p]), nv = (p === 'right' || p === 'bottom') ? v - delta : v + delta;
    return `${who}${p}: ${s[p]} should be ${px(nv)}`;
  }

  function makeAdder(out, slide) {
    return f => {
      const rec = { slide: slide.id, element: f.el ? describe(f.el) : f.element, check: f.check, severity: f.severity,
        what: f.what, offset: f.offset == null ? null : r1(f.offset), measured: f.measured || null,
        suggestion: f.suggestion || '', note: f.note || '', box: rb(f.box || (f.el && rectOf(f.el))), mark: f.mark || null,
        short: f.short || '', score: 0 };
      rec.score = r1(Math.abs(f.offset || 0) * (WEIGHT[f.severity] || 0.2) * (f.weight || 1));
      Object.defineProperty(rec, 'el', { value: f.el, enumerable: false });
      out.push(rec);
    };
  }

  /* ---- check 1: content centered inside its own container */
  function centerRule(el, cs) {
    let cX = false, cY = false;
    const d = cs.display;
    if (/flex/.test(d)) {
      const col = /column/.test(cs.flexDirection);
      const jc = cs.justifyContent === 'center', ai = cs.alignItems === 'center';
      cX = col ? ai : jc; cY = col ? jc : ai;
      if (el.classList.contains('chip')) cX = true;   // symmetric padding centers it
    } else if (/grid/.test(d)) {
      cX = cs.justifyItems === 'center' || cs.justifyContent === 'center';
      cY = cs.alignItems === 'center' || cs.alignContent === 'center';
    } else if (cs.textAlign === 'center' && [...el.childNodes].some(n => n.nodeType === 3 && n.data.trim())) cX = true;
    return { cX, cY };
  }

  function checkContainers(slide, add) {
    for (const el of slide.querySelectorAll('*')) {
      if (el.closest('aside, svg') || !shown(el)) continue;
      const cs = getComputedStyle(el);
      const { cX, cY } = centerRule(el, cs);
      if (!cX && !cY) continue;
      const ct = contentOf(el);
      if (!ct.box) continue;
      const bb = rectOf(el);
      const inner = B(bb.l + parseFloat(cs.borderLeftWidth) + parseFloat(cs.paddingLeft), bb.t + parseFloat(cs.borderTopWidth) + parseFloat(cs.paddingTop),
        bb.r - parseFloat(cs.borderRightWidth) - parseFloat(cs.paddingRight), bb.b - parseFloat(cs.borderBottomWidth) - parseFloat(cs.paddingBottom));
      const hasText = ct.lines.length > 0, tol = hasText ? opts.textTol : opts.tol;
      const bdx = cxOf(ct.box) - cxOf(inner), bdy = cyOf(ct.box) - cyOf(inner);
      const idx = cxOf(ct.ink) - cxOf(inner), idy = cyOf(ct.optical) - cyOf(inner);
      const measured = { container: rb(inner), contentBox: rb(ct.box), ink: rb(ct.ink), optical: rb(ct.optical) };
      const mark = { x: r1(cxOf(inner)), y: r1(cyOf(inner)) };
      if (cX && Math.abs(bdx) > tol)
        add({ el, check: 'center-in-container', severity: 'fix', offset: bdx, measured, mark, short: `content ${dirWords(bdx)} of center`,
          what: `content box is ${dirWords(bdx)} of the container center (layout, not font metrics)`, suggestion: `shift content by ${r1(-bdx)}px in x` });
      else if (cX && Math.abs(idx) > opts.inkTol)
        add({ el, check: 'center-in-container (ink)', severity: 'metrics', offset: idx, measured, mark, short: `ink ${dirWords(idx)}`,
          what: `layout is centered; the visible ink is ${dirWords(idx)} of center (glyph or icon shape)` });
      if (cY && Math.abs(bdy) > tol)
        add({ el, check: 'center-in-container', severity: 'fix', offset: bdy, measured, mark, short: `content ${dirWords(null, bdy)}`,
          what: `content box sits ${dirWords(null, bdy)} in the container (layout, not font metrics)`, suggestion: `shift content by ${r1(-bdy)}px in y` });
      else if (cY && Math.abs(idy) > opts.inkTol)
        add({ el, check: 'center-in-container (optical)', severity: 'metrics', offset: idy, measured, mark, short: `optical ${dirWords(null, idy)}`,
          what: `line box is centered; glyph top to baseline sits ${dirWords(null, idy)} (font metrics)`,
          suggestion: hasText ? `optical fix: padding-top ${r1(-2 * idy)}px or translateY(${r1(-idy)}px) on the text` : `nudge the icon by ${r1(-idy)}px in y` });
      if (ct.ink.l < bb.l - opts.tol || ct.ink.r > bb.r + opts.tol || ct.ink.t < bb.t - opts.tol || ct.ink.b > bb.b + opts.tol)
        add({ el, check: 'overflow', severity: 'fix', offset: Math.max(bb.l - ct.ink.l, ct.ink.r - bb.r, bb.t - ct.ink.t, ct.ink.b - bb.b), measured,
          short: 'content overflows', what: 'drawn content extends outside the container box' });
    }
  }

  /* ---- check 2: centered against a partner shape */
  function circlesOf(slide) {
    const out = [];
    for (const el of slide.querySelectorAll('div, p')) {
      if (el.closest('aside') || !shown(el)) continue;
      const cs = getComputedStyle(el), b = rectOf(el);
      if (Math.abs(wOf(b) - hOf(b)) > 1 || wOf(b) < 80) continue;
      const rad = cs.borderTopLeftRadius;
      if (!(/50%/.test(rad) || parseFloat(rad) >= wOf(b) / 2 - 1)) continue;
      out.push({ el, x: cxOf(b), y: cyOf(b), r: wOf(b) / 2 });
    }
    for (const c of slide.querySelectorAll('svg circle')) {
      if (c.querySelector('animateMotion') || c.closest('defs, symbol') || !shown(c)) continue;
      const m = c.getScreenCTM(); if (!m) continue;
      const p = mapPt(m, c.cx.baseVal.value, c.cy.baseVal.value), r = c.r.baseVal.value * Math.hypot(m.a, m.b) / K;
      if (r < 40) continue;
      out.push({ el: c, x: p.x, y: p.y, r });
    }
    return out;
  }
  const inC = (c, x, y) => Math.hypot(x - c.x, y - c.y) < c.r;
  const concentric = (a, b) => Math.hypot(a.x - b.x, a.y - b.y) < 2;

  function regionCentroid(ins, outs, bound) {
    let sx = 0, sy = 0, n = 0;
    for (let y = bound.t; y <= bound.b; y += 2) for (let x = bound.l; x <= bound.r; x += 2) {
      if (ins.every(c => inC(c, x, y)) && !outs.some(c => inC(c, x, y))) { sx += x; sy += y; n++; }
    }
    return n ? { x: sx / n, y: sy / n } : null;
  }

  function checkPartners(slide, comps, add) {
    const circles = circlesOf(slide);
    const cands = comps.filter(c => c.kind === 'content' && (c.type === 'text' || c.el.matches('.core')));
    for (const c of cands) {
      const isText = c.type === 'text';
      const P = isText ? { x: cxOf(c.content.ink), y: cyOf(c.content.optical) } : { x: cxOf(c.box), y: cyOf(c.box) };
      const inside = circles.filter(o => o.el !== c.el && !o.el.contains(c.el) && inC(o, P.x, P.y));
      if (!inside.length) continue;
      const inner = inside.reduce((a, b) => (b.r < a.r ? b : a));
      const smaller = circles.filter(o => o !== inner && concentric(o, inner) && o.r < inner.r);
      let target, how, severity = 'fix';
      if (smaller.length) {
        const ri = Math.max(...smaller.map(o => o.r));
        const mid = (inner.r + ri) / 2;
        if (Math.abs(P.x - inner.x) < Math.abs(P.y - inner.y)) { target = { x: inner.x, y: inner.y + Math.sign(P.y - inner.y) * mid }; }
        else { target = { x: inner.x + Math.sign(P.x - inner.x) * mid, y: inner.y }; }
        how = `middle of its ring band (r ${r1(ri)} to ${r1(inner.r)})`;
      } else {
        const overl = circles.filter(o => !inside.includes(o) && !concentric(o, inner) && Math.hypot(o.x - inner.x, o.y - inner.y) < o.r + inner.r);
        const insNC = inside.filter(o => !inside.some(q => q !== o && concentric(q, o) && q.r < o.r));
        if (overl.length || insNC.length > 1) {
          const bound = B(inner.x - inner.r, inner.y - inner.r, inner.x + inner.r, inner.y + inner.r);
          target = regionCentroid(insNC, overl, bound); severity = 'soft';
          how = insNC.length > 1 ? 'centroid of the shared overlap region' : 'centroid of the part of its circle no other circle covers';
          if (!target) continue;
        } else { target = { x: inner.x, y: inner.y }; how = 'center of its circle'; }
      }
      const dx = P.x - target.x, dy = P.y - target.y;
      const tol = severity === 'soft' ? opts.softTol : isText ? opts.inkTol : opts.tol;
      const measured = { center: { x: r1(P.x), y: r1(P.y) }, target: { x: r1(target.x), y: r1(target.y) }, circle: { x: r1(inner.x), y: r1(inner.y), r: r1(inner.r) } };
      const mark = { x: r1(target.x), y: r1(target.y) };
      const what = `${isText ? 'optical center' : 'center'} is ${dirWords(dx, dy) || 'on'} the ${how}`;
      partnerLog.push({ slide: slide.id, element: c.name, against: how, dx: r1(dx), dy: r1(dy), ...measured });
      if (Math.abs(dx) > tol || Math.abs(dy) > tol) {
        const s = [Math.abs(dx) > tol ? suggest(c.el, 'x', -dx) : '', Math.abs(dy) > tol ? suggest(c.el, 'y', -dy) : ''].filter(Boolean).join('; ');
        add({ el: c.el, check: 'center-on-partner', severity, offset: Math.hypot(Math.abs(dx) > tol ? dx : 0, Math.abs(dy) > tol ? dy : 0),
          measured, mark, what, suggestion: s, short: dirWords(Math.abs(dx) > tol ? dx : null, Math.abs(dy) > tol ? dy : null),
          note: severity === 'soft' ? 'target is a region centroid, a judgment call rather than hard geometry' : '' });
      }
    }
    checkArt(slide, add);
    checkBands(slide, comps, add);
    checkConnectors(slide, comps, add);
    checkCaptions(slide, comps, add);
  }

  // Illustration svgs that span (nearly) the full width of their card or tile: is the drawing centered in x?
  function checkArt(slide, add) {
    for (const svg of slide.querySelectorAll('svg')) {
      const p = svg.parentElement;
      if (svg.ownerSVGElement || !p || p.matches('section.slide') || svg.closest('aside') || !shown(svg)) continue;
      if (centerRule(p, getComputedStyle(p)).cX) continue;   // already covered as a centered container
      if (comp(p).rotated) continue;                          // a tilted frame has no meaningful x center
      const sb = rectOf(svg), pb = rectOf(p);
      if (wOf(sb) < 0.9 * wOf(pb) || wOf(sb) >= 1800) continue;
      const ink = svgInk(svg), dx = cxOf(ink) - cxOf(pb);
      if (Math.abs(dx) > opts.inkTol)
        add({ el: svg, check: 'art-center', severity: 'fix', offset: dx, box: ink, mark: { x: r1(cxOf(pb)), y: r1(cyOf(ink)), line: 'v' },
          measured: { inkCx: r1(cxOf(ink)), containerCx: r1(cxOf(pb)), ink: rb(ink) },
          what: `drawing is ${dirWords(dx)} of the center of ${describe(p)}`,
          suggestion: `shift the drawing ${r1(-dx)}px in x (in viewBox units: ${r1(-dx * (svg.viewBox.baseVal && svg.viewBox.baseVal.width ? svg.viewBox.baseVal.width / wOf(sb) : 1))})`,
          short: dirWords(dx) });
    }
  }

  // Text sitting in rows of a ruled svg rectangle (the clapperboard on #demo).
  function checkBands(slide, comps, add) {
    for (const svg of slide.querySelectorAll('svg')) {
      if (svg.closest('aside') || !shown(svg)) continue;
      const sb = rectOf(svg); if (wOf(sb) >= 1800) continue;
      const m = svg.getScreenCTM(); if (!m) continue;
      const lines = [];
      for (const p of svg.querySelectorAll('path')) {
        const re = /M\s*(-?[\d.]+)[ ,]+(-?[\d.]+)\s*H\s*(-?[\d.]+)/g; let g;
        while ((g = re.exec(p.getAttribute('d') || ''))) lines.push({ x1: +g[1], y: +g[2], x2: +g[3] });
      }
      if (!lines.length) continue;
      for (const r of svg.querySelectorAll('rect')) {
        const x = r.x.baseVal.value, y = r.y.baseVal.value, w = r.width.baseVal.value, h = r.height.baseVal.value;
        const ys = lines.filter(l => l.y > y && l.y < y + h && Math.abs(l.x2 - l.x1) > 0.8 * w).map(l => l.y).sort((a, b) => a - b);
        if (!ys.length) continue;
        const edges = [y, ...ys, y + h].map(v => mapPt(m, x, v).y);
        const left = mapPt(m, x, y).x, right = mapPt(m, x + w, y).x;
        const heights = edges.slice(1).map((v, i) => r1(v - edges[i]));
        if (Math.max(...heights) - Math.min(...heights) > opts.spacingTol)
          add({ el: svg, check: 'band-spacing', severity: 'info', offset: Math.max(...heights) - Math.min(...heights), measured: { bandHeights: heights },
            what: `ruled rows have unequal heights: ${heights.join(', ')} px`, short: 'unequal rows' });
        const rows = [];
        for (const c of comps) {
          if (c.type !== 'text' || c.kind !== 'content') continue;
          const P = { x: cxOf(c.content.ink), y: cyOf(c.content.optical) };
          if (P.x < left || P.x > right) continue;
          const i = edges.findIndex((v, k) => k < edges.length - 1 && P.y >= v && P.y < edges[k + 1]);
          if (i < 0) continue;
          const mid = (edges[i] + edges[i + 1]) / 2, dy = P.y - mid;
          rows.push({ c, inset: c.vb.l - left });
          if (Math.abs(dy) > opts.inkTol)
            add({ el: c.el, check: 'center-on-partner', severity: 'fix', offset: dy, mark: { x: r1(P.x), y: r1(mid) },
              measured: { opticalCenterY: r1(P.y), rowTop: r1(edges[i]), rowBottom: r1(edges[i + 1]), rowCenter: r1(mid) },
              what: `text is ${dirWords(null, dy)} of the middle of its ruled row ${i + 1}`, suggestion: suggest(c.el, 'y', -dy), short: dirWords(null, dy) });
        }
        if (rows.length > 1) {
          const ins = rows.map(q => q.inset), spread = Math.max(...ins) - Math.min(...ins);
          if (spread > opts.textTol) add({ el: svg, check: 'band-inset', severity: 'fix', offset: spread, measured: { insets: ins.map(r1) },
            what: `text rows start at different insets from the rectangle edge: ${ins.map(r1).join(', ')} px`, short: 'uneven insets' });
        }
      }
    }
  }

  // Small arrow svgs between two solid shapes should sit in the middle of the gap, on the shapes' center line.
  function checkConnectors(slide, comps, add) {
    const solids = [...slide.querySelectorAll('*')].filter(el => !el.closest('aside, svg') && !el.matches(CHROME) && shown(el) && isSolid(getComputedStyle(el)))
      .map(el => ({ el, b: rectOf(el) })).filter(s => wOf(s.b) < 1800 && wOf(s.b) > 30);
    for (const c of comps) {
      if (c.type !== 'svg' || c.kind !== 'content' || wOf(c.box) > 140 || hOf(c.box) > 140) continue;
      const a = c.vb, acy = cyOf(a), acx = cxOf(a);
      const near = s => s.b.t - 30 < acy && s.b.b + 30 > acy;
      const L = solids.filter(s => near(s) && s.b.r <= acx && acx - s.b.r < 200).sort((p, q) => q.b.r - p.b.r || wOf(p.b) - wOf(q.b))[0];
      const R = solids.filter(s => near(s) && s.b.l >= acx && s.b.l - acx < 200).sort((p, q) => p.b.l - q.b.l || wOf(p.b) - wOf(q.b))[0];
      if (!L || !R) continue;
      const tx = (L.b.r + R.b.l) / 2, ty = (cyOf(L.b) + cyOf(R.b)) / 2;
      const dx = acx - tx, dy = acy - ty, tol = opts.textTol;
      if (Math.abs(dx) <= tol && Math.abs(dy) <= tol) continue;
      add({ el: c.el, check: 'connector', severity: 'fix', offset: Math.hypot(Math.abs(dx) > tol ? dx : 0, Math.abs(dy) > tol ? dy : 0), mark: { x: r1(tx), y: r1(ty) },
        measured: { arrowInk: rb(a), gap: [r1(L.b.r), r1(R.b.l)], neighborsCenterY: r1(ty) },
        what: `arrow is ${dirWords(Math.abs(dx) > tol ? dx : null, Math.abs(dy) > tol ? dy : null)} of the middle between ${describe(L.el)} and ${describe(R.el)}`,
        suggestion: [Math.abs(dx) > tol ? suggest(c.el, 'x', -dx) : '', Math.abs(dy) > tol ? suggest(c.el, 'y', -dy) : ''].filter(Boolean).join('; '),
        short: dirWords(Math.abs(dx) > tol ? dx : null, Math.abs(dy) > tol ? dy : null) });
    }
  }

  // Centered captions directly under (or over) a shape share its center line.
  function checkCaptions(slide, comps, add) {
    const solids = comps.filter(c => c.kind === 'content' && (c.type === 'solid' || c.type === 'svg'));
    for (const c of comps) {
      if (c.type !== 'text' || c.kind !== 'content' || c.align !== 'center') continue;
      const P = { x: cxOf(c.vb), y: cyOf(c.vb) };
      if (solids.some(o => o.el !== c.el && P.x > o.box.l && P.x < o.box.r && P.y > o.box.t && P.y < o.box.b)) continue;   // a label inside a shape, not a caption
      const gap = o => c.vb.t >= o.box.b - 2 ? c.vb.t - o.box.b : o.box.t >= c.vb.b - 2 ? o.box.t - c.vb.b : Infinity;   // caption outside the shape
      const s = solids.filter(o => o.el !== c.el && Math.min(o.box.r, c.box.r) - Math.max(o.box.l, c.box.l) > 0.5 * Math.min(wOf(o.box), wOf(c.box)) && gap(o) < 120)
        .sort((p, q) => gap(p) - gap(q))[0];
      if (!s) continue;
      const dx = cxOf(c.content.ink) - cxOf(s.box);
      if (Math.abs(dx) > opts.textTol)
        add({ el: c.el, check: 'caption-center', severity: Math.abs(cxOf(c.box) - cxOf(s.box)) > opts.textTol ? 'fix' : 'metrics', offset: dx,
          mark: { x: r1(cxOf(s.box)), y: r1(cyOf(c.vb)) }, measured: { captionInkCx: r1(cxOf(c.content.ink)), shapeCx: r1(cxOf(s.box)) },
          what: `caption is ${dirWords(dx)} of the center of ${s.name}`, suggestion: suggest(c.el, 'x', -dx), short: dirWords(dx) });
    }
  }

  /* ---- check 3: shared edges and near misses */
  const EDGE_AXIS = { l: 'x', r: 'x', cx: 'x', t: 'y', b: 'y', cy: 'y' };
  const edgeVal = (c, k) => k === 'cx' ? cxOf(c.vb) : k === 'cy' ? cyOf(c.vb) : c.vb[k];
  const edgesOf = c => {
    const e = ['t', 'b', 'cy'];
    if (c.type !== 'text') e.push('l', 'r', 'cx');
    else if (c.align === 'center') e.push('cx');
    else if (c.align === 'right' || c.align === 'end') e.push('r');
    else e.push('l');
    return e;
  };
  const GUIDES = { l: [ML], r: [MR], cx: [W / 2], cy: [H / 2], t: [], b: [] };
  const EDGE_WORD = { l: 'left edge', r: 'right edge', cx: 'center x', t: 'top', b: 'bottom', cy: 'center y' };

  function checkNearMiss(slide, comps, add) {
    const items = comps.filter(c => (c.kind === 'content' || c.kind === 'title') && !c.rotated);
    const related = (a, b, axis) => axis === 'x'
      ? Math.max(a.vb.t, b.vb.t) - Math.min(a.vb.b, b.vb.b) < 300
      : Math.max(a.vb.l, b.vb.l) - Math.min(a.vb.r, b.vb.r) < 250;
    const tolOf = (...cs) => cs.some(c => c.type === 'text') ? opts.textTol : opts.tol;
    const support = (k, v) => items.filter(c => edgesOf(c).includes(k) && Math.abs(edgeVal(c, k) - v) <= tolOf(c)).length +
      (GUIDES[k].some(g => Math.abs(g - v) <= opts.tol) ? 2 : 0);
    const round = v => (Math.abs(v - Math.round(v / 4) * 4) < 0.6 ? 1 : 0);
    const seen = new Map();
    const inkL = c => c.type === 'text' ? c.content.ink.l : c.vb.l;
    const flag = (mover, k, v, target, partners, other) => {
      const d = target - v, axis = EDGE_AXIS[k];
      if (seen.has(mover.el) && seen.get(mover.el).has(axis)) return;   // closest miss per element and axis wins
      if (!seen.has(mover.el)) seen.set(mover.el, new Set());
      seen.get(mover.el).add(axis);
      // left-aligned text: if the glyph ink already lines up, the box offset is optical compensation
      const optical = k === 'l' && (mover.type === 'text' || (other && other.type === 'text')) &&
        Math.abs(inkL(mover) - (other ? inkL(other) : target)) <= opts.textTol;
      const sev = optical ? 'metrics' : 'fix';
      add({ el: mover.el, check: 'near-miss', severity: sev, offset: d, axis,
        note: optical ? `glyph ink left edges already align (${r1(inkL(mover))} vs ${r1(other ? inkL(other) : target)}): likely optical compensation, leave` : '',
        measured: { edge: k, value: r1(v), target: r1(target), partners, inkLeft: mover.type === 'text' ? r1(inkL(mover)) : undefined },
        mark: axis === 'x' ? { x: r1(target), y: r1(cyOf(mover.vb)), line: 'v' } : { x: r1(cxOf(mover.vb)), y: r1(target), line: 'h' },
        what: `${EDGE_WORD[k]} ${r1(v)} is ${r1(Math.abs(d))}px off ${r1(target)} (${partners})${mover.type === 'text' ? ' [text: x from line box, y from glyph top / baseline]' : ''}`,
        suggestion: suggest(mover.el, axis, d), short: `${EDGE_WORD[k]} ${d > 0 ? '+' : ''}${r1(d)}px` });
    };
    const found = [];
    for (let i = 0; i < items.length; i++) for (let j = i + 1; j < items.length; j++) {
      const a = items[i], b = items[j];
      const shared = edgesOf(a).filter(k => edgesOf(b).includes(k));
      // already aligned on some edge of this axis (say centers): the other edges differ by design
      const aligned = ax => shared.some(k => EDGE_AXIS[k] === ax && Math.abs(edgeVal(a, k) - edgeVal(b, k)) <= tolOf(a, b));
      for (const k of shared) {
        if (aligned(EDGE_AXIS[k])) continue;
        const va = edgeVal(a, k), vb = edgeVal(b, k), d = Math.abs(va - vb);
        if (d <= tolOf(a, b) || d > opts.nearMax || !related(a, b, EDGE_AXIS[k])) continue;
        found.push({ a, b, k, va, vb, d });
      }
    }
    found.sort((p, q) => p.d - q.d);
    for (const f of found) {
      const sa = support(f.k, f.va), sb = support(f.k, f.vb);
      const aMoves = sa < sb || (sa === sb && round(f.va) < round(f.vb)) || (sa === sb && round(f.va) === round(f.vb) && f.a.type === 'text' && f.b.type !== 'text');
      const [mover, vm, vt, other] = aMoves ? [f.a, f.va, f.vb, f.b] : [f.b, f.vb, f.va, f.a];
      flag(mover, f.k, vm, vt, `${EDGE_WORD[f.k]} of ${other.name}`, other);
    }
    for (const c of items) for (const k of edgesOf(c)) for (const g of GUIDES[k]) {
      const v = edgeVal(c, k), d = Math.abs(v - g);
      if (d > tolOf(c) && d <= opts.nearMax) flag(c, k, v, g, `guide ${g}`, null);
    }
  }

  /* ---- check 4: even spacing of sibling rows, columns and grids */
  function checkSpacing(slide, add) {
    const els = [...slide.querySelectorAll(COMP + ', .frame')].filter(el => !el.closest('aside') && !el.matches(CHROME + ', .label') && shown(el));
    const groups = new Map();
    for (const el of els) {
      const key = [el.parentElement, el.tagName, [...el.classList].filter(c => !STATE_CLS.test(c)).sort().join('.')];
      const k = groups.get(key[0]) || new Map(); groups.set(key[0], k);
      const id = key[1] + '|' + key[2];
      if (!k.has(id)) k.set(id, []);
      k.get(id).push(comp(el));
    }
    for (const byKey of groups.values()) for (const list of byKey.values()) {
      const cs = list.filter(c => c.kind !== 'bleed' && !c.rotated);
      if (cs.length < 3) continue;
      const lines = (axis) => {
        // rows: overlap in y, equal width; columns: overlap in x, equal height
        const out = [];
        for (const c of cs) {
          const g = out.find(g => g.every(o => axis === 'row'
            ? Math.min(o.vb.b, c.vb.b) - Math.max(o.vb.t, c.vb.t) > 0 && Math.abs(wOf(o.vb) - wOf(c.vb)) <= opts.nearMax
            : Math.min(o.vb.r, c.vb.r) - Math.max(o.vb.l, c.vb.l) > 0 && Math.abs(hOf(o.vb) - hOf(c.vb)) <= opts.nearMax));
          if (g) g.push(c); else out.push([c]);
        }
        return out.filter(g => g.length >= 3 || (g.length === 2 && cs.length >= 4));
      };
      const rows = lines('row'), cols = lines('col');
      const gapsOf = (g, axis) => {
        const s = [...g].sort((a, b) => axis === 'row' ? a.vb.l - b.vb.l : a.vb.t - b.vb.t);
        const text = s.some(c => c.type === 'text');
        const gaps = s.slice(1).map((c, i) => axis === 'row' ? (text ? c.vb.l - s[i].vb.l : c.vb.l - s[i].vb.r) : (text ? c.vb.b - s[i].vb.b : c.vb.t - s[i].vb.b));
        return { s, gaps, text };
      };
      const report = (g, axis) => {
        const { s, gaps, text } = gapsOf(g, axis);
        if (!text && gaps.some(v => v < 0)) return [];   // overlapping shapes (a Venn) are not a spaced row
        if (s.length >= 3) {
          const spread = Math.max(...gaps) - Math.min(...gaps);
          if (spread > opts.spacingTol) {
            const first = axis === 'row' ? s[0].vb.l : s[0].vb.t, lastV = axis === 'row' ? s[s.length - 1].vb.l : s[s.length - 1].vb.t;
            const pitch = (lastV - first) / (s.length - 1);
            const fixes = s.map((c, i) => ({ c, d: first + i * pitch - (axis === 'row' ? c.vb.l : c.vb.t) })).filter(q => Math.abs(q.d) > opts.tol)
              .map(q => suggest(q.c.el, axis === 'row' ? 'x' : 'y', q.d)).filter(Boolean);
            add({ el: s[0].el, element: s[0].name, check: 'even-spacing', severity: 'fix', offset: spread, box: s.map(c => c.box).reduce(join),
              measured: { [text ? 'pitches' : 'gaps']: gaps.map(r1), members: s.map(c => c.name) },
              what: `${s.length} ${s[0].name} in a ${axis === 'row' ? 'row' : 'column'} have uneven ${text ? 'pitch' : 'gaps'}: ${gaps.map(r1).join(', ')} px`,
              suggestion: fixes.join('; '), short: `uneven ${text ? 'pitch' : 'gaps'}` });
          }
        }
        // size near misses
        const dim = axis === 'row' ? wOf : hOf;
        const sizes = s.map(c => dim(c.vb)), sd = Math.max(...sizes) - Math.min(...sizes);
        if (sd > (text ? opts.textTol : opts.tol) && sd <= opts.nearMax && !text)
          add({ el: s[0].el, element: s[0].name, check: 'equal-size', severity: 'fix', offset: sd, box: s.map(c => c.box).reduce(join),
            measured: { sizes: sizes.map(r1) }, what: `siblings almost share a ${axis === 'row' ? 'width' : 'height'}: ${sizes.map(r1).join(', ')} px`, short: 'unequal sizes' });
        // a row that runs nearly margin to margin should run exactly margin to margin
        if (axis === 'row' && s.length >= 3 && !text) {
          const L = s[0].vb.l, R = s[s.length - 1].vb.r;
          const offL = L - ML, offR = MR - R;
          if (Math.abs(offL) <= opts.nearMax && Math.abs(offR) <= opts.nearMax && (Math.abs(offL) > opts.tol || Math.abs(offR) > opts.tol)) {
            const w = wOf(s[0].vb), pitch = (MR - ML - w) / (s.length - 1);
            add({ el: s[0].el, element: s[0].name, check: 'span-margins', severity: 'fix', offset: Math.max(Math.abs(offL), Math.abs(offR)), box: B(L, s[0].vb.t, R, s[0].vb.b),
              measured: { from: r1(L), to: r1(R), pitch: r1(gapsOf(g, 'row').s.length > 1 ? s[1].vb.l - s[0].vb.l : 0) },
              what: `row of ${s.length} runs ${r1(L)} to ${r1(R)}, not ${ML} to ${MR} (${Math.abs(offL) > opts.tol ? r1(offL) + 'px in at left' : 'left ok'}, ${Math.abs(offR) > opts.tol ? r1(offR) + 'px short at right' : 'right ok'})`,
              suggestion: `pitch ${r1(pitch)}px from left ${ML} (or widen each by ${r1((offR + offL) / s.length)}px)`, short: `row ends ${r1(R)} not ${MR}` });
          }
        }
        return gaps;
      };
      const rg = rows.map(g => report(g, 'row')), cg = cols.map(g => report(g, 'col'));
      if (rows.length >= 2 && cols.length >= 2 && !cs.some(c => c.type === 'text')) {
        const hg = rg.flat(), vg = cg.flat();
        const h = hg.reduce((a, b) => a + b, 0) / hg.length, v = vg.reduce((a, b) => a + b, 0) / vg.length;
        if (Math.abs(h - v) > opts.spacingTol)
          add({ el: cs[0].el, element: `grid of ${cs.length} ${cs[0].name}`, check: 'grid-gaps', severity: 'info', offset: Math.abs(h - v), box: cs.map(c => c.box).reduce(join),
            measured: { columnGap: r1(h), rowGap: r1(v) }, what: `grid gaps differ: ${r1(h)}px between columns, ${r1(v)}px between rows`, short: 'grid gaps differ' });
      }
    }
  }

  /* ---- check 5: margins and balance */
  function checkMargins(slide, comps, add) {
    const content = comps.filter(c => c.kind === 'content' && !c.el.matches('.title'));
    const g = content.map(c => c.vb).reduce(join, null);
    const hasPanel = !!slide.querySelector('.panel');
    for (const c of content) {
      if (c.rotated) continue;
      const outL = ML - c.vb.l, outR = c.vb.r - MR;
      const tol = c.type === 'text' ? opts.textTol : opts.tol;
      if (outL > tol || outR > tol)
        add({ el: c.el, check: 'margins', severity: hasPanel ? 'fix' : 'info', offset: Math.max(outL, outR),
          measured: { left: r1(c.vb.l), right: r1(c.vb.r) }, mark: outL > tol ? { x: ML, y: r1(cyOf(c.vb)), line: 'v' } : { x: MR, y: r1(cyOf(c.vb)), line: 'v' },
          what: `crosses the ${outL > tol ? `left margin ${ML} by ${r1(outL)}` : `right margin ${MR} by ${r1(outR)}`}px${hasPanel ? '' : ' (slide has no panel, margins are a convention here)'}`,
          suggestion: outL > tol ? suggest(c.el, 'x', outL) : suggest(c.el, 'x', -outR), short: `past margin by ${r1(Math.max(outL, outR))}px` });
    }
    if (!g) return null;
    return { slide: slide.id, group: rb(g), left: r1(g.l), right: r1(W - g.r), top: r1(g.t), bottom: r1(H - g.b),
      lr: r1(g.l - (W - g.r)), tb: r1(g.t - (H - g.b)), centerX: r1(cxOf(g) - W / 2), centerY: r1(cyOf(g) - H / 2) };
  }

  /* ---- check 6: the same kind of thing at the same place on every slide */
  const CONSIST = [
    { sel: '.panel', keys: ['l', 't', 'r', 'b'] }, { sel: '.act', keys: ['l', 't'] }, { sel: '.rec', keys: ['r', 'b'] },
    { sel: '.no', keys: ['l', 'b'] }, { sel: '.tc', keys: ['r', 'b'] }, { sel: '.title', keys: ['l', 'b'], first: true },
    { sel: '.bignum', keys: ['l', 't'] }, { sel: '.sect-text', keys: ['l', 'b'] }, { sel: '.sect-text h2', keys: ['l'] },
    { sel: '.statement', keys: ['l', 't'], first: true }, { sel: '.perf.l', keys: ['l'] }, { sel: '.perf.r', keys: ['r'] },
  ];
  function checkConsistency(results) {
    const out = [];
    for (const spec of CONSIST) {
      const rows = [];
      for (const s of slides) {
        const el = s.querySelector(spec.sel); if (!el || !shown(el)) continue;
        const c = comp(el);
        let vb = c.vb;
        if (spec.first && c.content && c.content.lines.length) {   // first line: cap top and baseline
          const l0 = c.content.lines[0]; vb = B(l0.box.l, l0.optical.t, l0.box.r, l0.base);
        } else if (c.type === 'text') vb = B(c.vb.l, c.vb.t, c.vb.r, c.content.lines[c.content.lines.length - 1].base);
        rows.push({ s, el, c, vb });
      }
      if (rows.length < 2) continue;
      for (const k of spec.keys) {
        const vals = rows.map(r => r.vb[k]);
        const tol = rows[0].c.type === 'text' ? opts.textTol : opts.tol;
        const counts = vals.map(v => vals.filter(q => Math.abs(q - v) <= tol).length);
        if (Math.max(...counts) === 1) {   // no two slides agree: nothing to call "usual"
          makeAdder(out, rows[0].s)({ el: rows[0].el, element: spec.sel, check: 'consistency', severity: 'info', offset: Math.max(...vals) - Math.min(...vals), weight: 0.8,
            measured: { key: k, values: Object.fromEntries(rows.map((r, i) => [r.s.id, r1(vals[i])])) },
            what: `${spec.sel} ${k} differs on every slide: ${rows.map((r, i) => `#${r.s.id} ${r1(vals[i])}`).join(', ')}`, short: 'differs per slide' });
          continue;
        }
        const mode = vals[counts.indexOf(Math.max(...counts))];
        rows.forEach((r, i) => {
          const d = vals[i] - mode;
          if (Math.abs(d) <= tol) return;
          const axis = /l|r/.test(k) ? 'x' : 'y';
          const add = makeAdder(out, r.s);
          add({ el: r.el, check: 'consistency', severity: Math.abs(d) <= opts.nearMax ? 'fix' : 'soft', offset: d, weight: 0.8,
            measured: { key: k, value: r1(vals[i]), usual: r1(mode), slidesAtUsual: Math.max(...counts), of: rows.length },
            what: `${spec.sel} ${k === 'b' && rows[0].c.type === 'text' ? 'baseline' : k === 't' && rows[0].c.type === 'text' ? 'glyph top' : EDGE_WORD[k] || k} is ${r1(vals[i])}, ${r1(Math.abs(d))}px ${axis === 'x' ? (d > 0 ? 'right of' : 'left of') : (d > 0 ? 'below' : 'above')} the usual ${r1(mode)} on ${Math.max(...counts)} of ${rows.length} slides`,
            suggestion: Math.abs(d) <= opts.nearMax ? suggest(r.el, axis, -d) : 'large difference, probably a different layout on purpose', short: `${spec.sel} ${d > 0 ? '+' : ''}${r1(d)}px vs other slides` });
        });
      }
    }
    return out;
  }

  /* ---------------------------------------------------------------- text and component checks
     Everything below works from the rendered text lines of a slide (slideText) and, where it
     needs per-letter precision, the ink box of each glyph (glyphBoxes). Checks and their names:
       occluded-text      something opaque is painted over the glyphs (elementsFromPoint sampling)
       clipped-text       ink cut by an overflow:hidden ancestor, or outside the 1920x1080 slide
       text-collision     ink of two text lines overlaps, or ink touches another box's border / svg stroke
       content-overflow   text ink past the edge of its own box
       unexpected-wrap    a label, chip or button that was meant to be one line wraps
       edge-tight         text ink within edgeMin px of the inside of its own box
       orphan             a soft-wrapped heading or statement ends on one short word
       component-overlap  sibling components whose boxes partly overlap
       small-text, low-contrast   legibility on a projector */
  const parseColor = s => {
    const m = /rgba?\(([^)]+)\)/.exec(s || ''); if (!m) return null;
    const p = m[1].split(/[ ,\/]+/).filter(Boolean).map(Number);
    return { r: p[0], g: p[1], b: p[2], a: p.length > 3 ? p[3] : 1 };
  };
  const hexColor = h => { const m = /^#([0-9a-f]{3}|[0-9a-f]{6})$/i.exec((h || '').trim()); if (!m) return null; let x = m[1]; if (x.length === 3) x = x.replace(/./g, '$&$&'); return { r: parseInt(x.slice(0, 2), 16), g: parseInt(x.slice(2, 4), 16), b: parseInt(x.slice(4), 16), a: 1 }; };
  const over = (top, under, alpha = 1) => { const a = top.a * alpha; return { r: top.r * a + under.r * (1 - a), g: top.g * a + under.g * (1 - a), b: top.b * a + under.b * (1 - a), a: 1 }; };
  const lum = c => { const f = v => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); }; return 0.2126 * f(c.r) + 0.7152 * f(c.g) + 0.0722 * f(c.b); };
  const ratio = (a, b) => { const x = lum(a), y = lum(b); return (Math.max(x, y) + 0.05) / (Math.min(x, y) + 0.05); };
  const effOpacity = el => { let o = 1; for (let n = el; n && n.nodeType === 1 && !n.matches('section.slide'); n = n.parentElement) o *= parseFloat(getComputedStyle(n).opacity); return o; };
  const sect = (a, b) => ({ w: Math.min(a.r, b.r) - Math.max(a.l, b.l), h: Math.min(a.b, b.b) - Math.max(a.t, b.t) });
  const inside = (a, b, t = 0) => a.l >= b.l - t && a.r <= b.r + t && a.t >= b.t - t && a.b <= b.b + t;   // a inside b
  const tiltCache = new Map();
  const tilted = el => {
    if (tiltCache.has(el)) return tiltCache.get(el);
    let res = false;
    for (let n = el; n && n.nodeType === 1 && !n.matches('section.slide'); n = n.parentElement) {
      const t = getComputedStyle(n).transform;
      if (t !== 'none' && !/^matrix\(1, 0, 0, 1,/.test(t) && !/^matrix\(([\d.]+), 0, 0, \1,/.test(t)) { res = true; break; }
    }
    tiltCache.set(el, res); return res;
  };
  // elements whose rest pose is only a frame of an animation (the dial sweep, the slow spin, the clapper): not static layout
  const ANIMATED = '.sweep-arm, .lens-focus, .iris, .clap, .vbar, .gframe, .scrubber, .pulse-ring, .playhead, .shock, .pdot, .glitch';
  const named = el => { const d = describe(el); if (d !== el.tagName.toLowerCase() && !/^div\.[a-z-]+$/.test(d) && !/^p\.[a-z-]+$/.test(d)) return d; const b = rectOf(el); return `${d} at ${Math.round(b.l)},${Math.round(b.t)} ${Math.round(wOf(b))}x${Math.round(hOf(b))}`; };
  const trunc = (t, n = 28) => (t.length > n ? t.slice(0, n - 1) + '...' : t);

  // every rendered text line of a slide, with its element; svg internals and notes excluded
  function slideText(slide) {
    const out = [], w = document.createTreeWalker(slide, NodeFilter.SHOW_TEXT);
    for (let n; (n = w.nextNode());) {
      if (/^[ \t\n\r\f]*$/.test(n.data)) continue;
      const el = n.parentElement;
      if (!el || el.closest('aside, script, style, defs, symbol, clipPath, mask, marker') || !shown(el, slide)) continue;
      // Kinetic type (js/deck.js) wraps each word or letter of a [data-split] heading in span.w / span.c. Those wrappers are
      // presentation only, so a line belongs to the element that would own the text without them: the heading (or its .mark)
      // is measured as one block, exactly as if it were not split. ln.split flags such lines.
      const wrap = el.closest('[data-split] .w'), owner = wrap ? wrap.parentElement : el;
      for (const ln of textLines(n)) { ln.el = owner; ln.split = !!wrap; ln.tilted = tilted(el); out.push(ln); }
    }
    return out;
  }

  // ink box of every letter of a line (per glyph, so a descender is not mistaken for the whole line box)
  function glyphBoxes(L) {
    if (L.glyphs) return L.glyphs;
    const cs = getComputedStyle(L.el), rg = document.createRange(), out = [];
    cv.font = `${cs.fontStyle} ${cs.fontWeight} ${cs.fontSize} ${cs.fontFamily}`;
    try { cv.letterSpacing = '0px'; } catch (e) { /* older engines */ }
    const up = cs.textTransform === 'uppercase';
    for (let i = L.start; i < L.end; i++) {
      const ch = L.node.data[i]; if (WS.test(ch)) continue;
      rg.setStart(L.node, i); rg.setEnd(L.node, i + 1);
      const r = rg.getClientRects()[0]; if (!r || !r.width) continue;
      const m = cv.measureText(up ? ch.toUpperCase() : ch), x = (r.left - OX) / K;
      out.push(B(x - m.actualBoundingBoxLeft, L.base - m.actualBoundingBoxAscent, x + m.actualBoundingBoxRight, L.base + m.actualBoundingBoxDescent));
    }
    return (L.glyphs = out);
  }

  const lineName = L => `${describe(L.el)} line "${trunc(L.text)}"`;

  /* ---- occluded-text: sample points over each letter; the first element hit that is not the text's
     own element or an ancestor and has an opaque background, image or fill sits on top of it.
     Limits: pointer-events:none elements and ::before/::after are invisible to hit testing. */
  function paintsOver(e) {
    const cs = getComputedStyle(e);
    if (cs.visibility === 'hidden' || cs.pointerEvents === 'none' || effOpacity(e) < 0.5) return false;
    if (e instanceof SVGElement) {
      if (e instanceof SVGSVGElement || !e.matches(SHAPES) || e.closest('defs, symbol, marker, clipPath, mask')) return false;
      if (e.closest(ANIMATED) || e.querySelector('animateMotion')) return false;
      if (e.matches('use')) return true;
      return (cs.fill !== 'none' && parseFloat(cs.fillOpacity) > 0.5) || (cs.stroke !== 'none' && parseFloat(cs.strokeWidth) > 0 && parseFloat(cs.strokeOpacity) > 0.5);
    }
    const bg = parseColor(cs.backgroundColor);
    return (!!bg && bg.a >= 0.5) || (cs.backgroundImage !== 'none');
  }

  function checkOcclusion(slide, lines, add) {
    const cands = [];
    for (const e of slide.querySelectorAll('*')) {
      if (e.closest('aside, defs, symbol, [data-overlay]') || !shown(e, slide) || !paintsOver(e)) continue;   // an overlay is meant to cover content
      const rs = e instanceof SVGElement ? [e.getBoundingClientRect()] : [...e.getClientRects()];
      cands.push({ e, rects: rs.filter(r => r.width && r.height).map(fromClient) });
    }
    if (!cands.length) return;
    const ovl = [document.getElementById('ruler-ov'), document.getElementById('ruler-panel')];
    for (const L of lines) {
      if (L.tilted) continue;
      const near = cands.filter(c => !c.e.contains(L.el) && c.rects.some(r => { const s = sect(r, L.ink); return s.w > 0 && s.h > 0; }));
      if (!near.length) continue;
      const hits = new Map(); let total = 0, ycov = [];
      for (const g of glyphBoxes(L)) for (const f of [0.1, 0.3, 0.5, 0.7, 0.9]) {
        const x = cxOf(g), y = g.t + hOf(g) * f; total++;
        for (const e of document.elementsFromPoint(OX + x * K, OY + y * K)) {
          if (!slide.contains(e)) continue;
          if (e === L.el || e.contains(L.el)) break;
          if (near.some(c => c.e === e)) { (hits.get(e) || hits.set(e, []).get(e)).push({ x, y, g }); ycov.push(y); break; }
        }
      }
      if (!total) continue;
      for (const [e, pts] of hits) {
        const frac = pts.length / total;
        if (pts.length < opts.occludeMin) continue;
        const box = pts.map(p => p.g).reduce(join);
        const mark = e.classList.contains('mark');
        add({ el: L.el, check: 'occluded-text', severity: 'fix', offset: Math.max(3, r1(frac * hOf(L.ink))), box, weight: 2,
          measured: { coveredPoints: pts.length, of: total, share: r1(frac), line: L.text, ink: rb(L.ink), coveredBy: describe(e) },
          what: `"${trunc(L.text, 40)}" is painted over by ${describe(e)} (${pts.length} of ${total} sample points, ${Math.round(frac * 100)}%)`,
          suggestion: mark ? 'the highlight paints after the earlier line: draw it behind the text (z-index:-1 pseudo element) or keep it off the line above'
            : `lower the stacking of ${describe(e)} or move it off the text`, short: 'text covered' });
      }
    }
  }

  /* ---- clipped-text: ink against the padding box of every overflow-clipping ancestor (the slide included) */
  const clipsOf = (el, slide, cache) => {
    if (cache.has(el)) return cache.get(el);
    const res = [];
    for (let n = el; n && n.nodeType === 1; n = n.parentElement) {
      const cs = getComputedStyle(n);
      if (/hidden|clip|auto|scroll/.test(cs.overflowX + cs.overflowY) && !(n instanceof SVGSVGElement) && !tilted(n)) {
        const b = rectOf(n);
        res.push({ n, box: B(b.l + parseFloat(cs.borderLeftWidth), b.t + parseFloat(cs.borderTopWidth), b.r - parseFloat(cs.borderRightWidth), b.b - parseFloat(cs.borderBottomWidth)),
          slide: n === slide, x: /hidden|clip|auto|scroll/.test(cs.overflowX), y: /hidden|clip|auto|scroll/.test(cs.overflowY) });
      }
      if (n === slide) break;
    }
    cache.set(el, res); return res;
  };
  function checkClipped(slide, lines, add) {
    const cache = new Map();
    for (const L of lines) {
      if (L.tilted) continue;
      for (const c of clipsOf(L.el, slide, cache)) {
        const k = L.ink, t = opts.clipTol;
        const cut = Math.max(c.x ? c.box.l - k.l : 0, c.x ? k.r - c.box.r : 0, c.y ? c.box.t - k.t : 0, c.y ? k.b - c.box.b : 0);
        if (cut <= t) continue;
        const gone = k.r < c.box.l || k.l > c.box.r || k.b < c.box.t || k.t > c.box.b;
        add({ el: L.el, check: 'clipped-text', severity: 'fix', offset: cut, box: L.ink, weight: 1.5,
          measured: { ink: rb(L.ink), clip: rb(c.box), clippedBy: c.slide ? 'slide' : describe(c.n) },
          what: `"${trunc(L.text, 40)}" is ${gone ? 'completely' : r1(cut) + 'px'} ${gone ? 'hidden' : 'cut off'} by ${c.slide ? 'the slide edge' : describe(c.n)}`,
          suggestion: c.slide ? 'move the text inside 0..1920 x 0..1080' : `enlarge ${describe(c.n)} or shrink / move the text`, short: gone ? 'text hidden' : `cut ${r1(cut)}px` });
        break;   // the innermost clip is the one that matters
      }
    }
  }

  /* ---- text-collision: glyph boxes of two lines overlapping, and glyphs touching another box's border or an svg stroke */
  function checkCollisions(slide, lines, add) {
    const L2 = lines.filter(l => !l.tilted);
    for (let i = 0; i < L2.length; i++) for (let j = i + 1; j < L2.length; j++) {
      const a = L2[i], b = L2[j];
      if (a.split && b.split && a.el === b.el && Math.abs(a.area.t - b.area.t) < 2) continue;   // words of one split heading share a line, as in one text node
      const s0 = sect(a.ink, b.ink);
      if (s0.w <= opts.collideTol || s0.h <= opts.collideTol) continue;
      let best = null;
      for (const g of glyphBoxes(a)) for (const h of glyphBoxes(b)) {
        const s = sect(g, h);
        if (s.w > opts.collideTol && s.h > opts.collideTol && (!best || s.w * s.h > best.s.w * best.s.h)) best = { g, h, s };
      }
      if (!best) continue;
      add({ el: a.el, check: 'text-collision', severity: 'fix', offset: Math.min(best.s.w, best.s.h), box: join(best.g, best.h), weight: 1.5,
        measured: { overlap: { w: r1(best.s.w), h: r1(best.s.h) }, a: a.text, b: b.text },
        what: `"${trunc(a.text, 30)}" and "${trunc(b.text, 30)}" overlap by ${r1(best.s.w)} x ${r1(best.s.h)}px (${describe(a.el)} / ${describe(b.el)})`,
        suggestion: 'add line spacing or move one of them', short: 'text overlaps text' });
    }
    // borders of boxes that are not the text's own container
    const boxes = [];
    for (const e of slide.querySelectorAll('*')) {
      if (e.closest('aside, svg, [data-overlay]') || !shown(e, slide) || tilted(e) || e.matches('.panel')) continue;
      const cs = getComputedStyle(e);
      const bw = [cs.borderTopWidth, cs.borderRightWidth, cs.borderBottomWidth, cs.borderLeftWidth].map(parseFloat);
      if (Math.max(...bw) < 2 || /none|hidden/.test(cs.borderTopStyle + cs.borderLeftStyle)) continue;
      const o = rectOf(e); if (wOf(o) >= 1800) continue;
      boxes.push({ e, o, i: B(o.l + bw[3], o.t + bw[0], o.r - bw[1], o.b - bw[2]) });
    }
    for (const L of L2) for (const bx of boxes) {
      if (bx.e.contains(L.el)) continue;
      const s = sect(L.ink, bx.o);
      if (s.w <= opts.collideTol || s.h <= opts.collideTol || inside(L.ink, bx.i)) continue;
      const g = glyphBoxes(L).find(q => { const t = sect(q, bx.o); return t.w > opts.collideTol && t.h > opts.collideTol && !inside(q, bx.i); });
      if (!g) continue;
      const depth = Math.min(sect(g, bx.o).w, sect(g, bx.o).h);
      add({ el: L.el, check: 'text-collision', severity: depth >= 2 ? 'fix' : 'metrics', offset: depth, box: g, weight: 1.2,
        measured: { glyph: rb(g), border: rb(bx.o) },
        what: `"${trunc(L.text, 30)}" crosses the border of ${describe(bx.e)}`, suggestion: 'move the text clear of the border', short: 'text on border' });
    }
    // svg strokes
    for (const sh of slide.querySelectorAll('svg path, svg line, svg polyline, svg polygon, svg rect, svg circle, svg ellipse')) {
      if (sh.closest('defs, symbol, marker, clipPath, mask, aside') || !shown(sh, slide) || sh.querySelector('animateMotion') || sh.closest(ANIMATED) || typeof sh.isPointInStroke !== 'function') continue;
      const cs = getComputedStyle(sh);
      if (cs.stroke === 'none' || !(parseFloat(cs.strokeWidth) > 0)) continue;
      const m = sh.getScreenCTM(); if (!m) continue;
      const bb = rectOf(sh), inv = m.inverse();
      for (const L of L2) {
        if (L.el.closest('svg') === sh.ownerSVGElement && L.el.closest('svg')) continue;
        const s = sect(L.ink, bb); if (s.w <= 0 || s.h <= 0) continue;
        let hit = null;
        outer: for (const g of glyphBoxes(L)) {
          const q = sect(g, bb); if (q.w <= 0 || q.h <= 0) continue;
          const x0 = Math.max(g.l, bb.l), x1 = Math.min(g.r, bb.r), y0 = Math.max(g.t, bb.t), y1 = Math.min(g.b, bb.b);
          for (let y = y0; y <= y1; y += 3) for (let x = x0; x <= x1; x += 3) {
            const p = new DOMPoint(OX + x * K, OY + y * K).matrixTransform(inv);
            if (sh.isPointInStroke(p)) { hit = g; break outer; }
          }
        }
        if (hit) add({ el: L.el, check: 'text-collision', severity: 'fix', offset: 3, box: hit, weight: 1.2, measured: { glyph: rb(hit) },
          what: `"${trunc(L.text, 30)}" touches a stroke of ${describe(sh.ownerSVGElement)}`, suggestion: 'move the text clear of the line', short: 'text on stroke' });
      }
    }
  }

  /* ---- holder checks: content-overflow and edge-tight, per box that draws its own background or border */
  function holderOf(el, slide) {
    for (let n = el; n && n !== slide; n = n.parentElement) {
      if (n.matches('.mark')) continue;
      const cs = getComputedStyle(n);
      const bg = parseColor(cs.backgroundColor);
      const bw = Math.max(...[cs.borderTopWidth, cs.borderRightWidth, cs.borderBottomWidth, cs.borderLeftWidth].map(parseFloat));
      if (cs.display !== 'inline' && ((bg && bg.a >= 0.5) || (bw >= 2 && !/none|hidden/.test(cs.borderTopStyle)))) return n;
    }
    return null;
  }
  function checkHolders(slide, lines, add) {
    const map = new Map();
    for (const L of lines) {
      if (L.tilted) continue;
      const h = holderOf(L.el, slide); if (!h || tilted(h)) continue;
      const m = map.get(h) || { ink: null, lines: [] }; map.set(h, m);
      m.ink = join(m.ink, L.ink); m.lines.push(L);
    }
    for (const [h, m] of map) {
      const cs = getComputedStyle(h), bb = rectOf(h);
      const inner = B(bb.l + parseFloat(cs.borderLeftWidth), bb.t + parseFloat(cs.borderTopWidth), bb.r - parseFloat(cs.borderRightWidth), bb.b - parseFloat(cs.borderBottomWidth));
      if (wOf(bb) >= 1800 || hOf(bb) >= 1000) continue;
      const clipped = /hidden|clip/.test(cs.overflowX + cs.overflowY);
      const gaps = { left: m.ink.l - inner.l, right: inner.r - m.ink.r, top: m.ink.t - inner.t, bottom: inner.b - m.ink.b };
      const worst = Object.entries(gaps).sort((a, b) => a[1] - b[1])[0];
      const cr = centerRule(h, cs);
      if (worst[1] < -opts.textTol && !clipped && !(cr.cX || cr.cY))
        add({ el: h, check: 'content-overflow', severity: 'fix', offset: -worst[1], box: m.ink, weight: 1.5, measured: { box: rb(bb), ink: rb(m.ink), gaps: Object.fromEntries(Object.entries(gaps).map(([k, v]) => [k, r1(v)])) },
          what: `text runs ${r1(-worst[1])}px past the ${worst[0]} edge of ${describe(h)}`, suggestion: 'widen or heighten the box, or shorten the text', short: `overflows ${r1(-worst[1])}px` });
      else if (worst[1] >= -opts.textTol && worst[1] < opts.edgeMin)
        add({ el: h, check: 'edge-tight', severity: 'soft', offset: opts.edgeMin - worst[1], box: m.ink, measured: { gaps: Object.fromEntries(Object.entries(gaps).map(([k, v]) => [k, r1(v)])) },
          what: `text ink is ${r1(worst[1])}px from the ${worst[0]} edge of ${describe(h)}`, suggestion: `more padding on the ${worst[0]} (at least ${opts.edgeMin}px)`, short: `${r1(worst[1])}px to ${worst[0]} edge` });
    }
  }

  /* ---- unexpected-wrap: things that should be one line */
  const ONE_LINE = '.chip, .label, .rec, .tc, .no, .act, .tl, .n, .keycap, .sbox, .who, .role, .q, .ctx .fill, [style*="nowrap"]';
  function checkWraps(slide, add) {
    for (const el of slide.querySelectorAll(ONE_LINE)) {
      if (el.closest('aside') || !shown(el, slide) || tilted(el) || el.querySelector('br') || /\n/.test(el.textContent.trim())) continue;
      const rows = new Set(contentOf(el).lines.map(l => Math.round(l.area.t / 6)));
      if (rows.size < 2) continue;
      add({ el, check: 'unexpected-wrap', severity: 'fix', offset: rows.size * 10, weight: 1,
        what: `text wraps onto ${rows.size} lines in ${describe(el)}, which reads as a one line item`, suggestion: 'widen the box, shorten the text, or set white-space:nowrap', short: `wraps to ${rows.size} lines` });
    }
  }

  /* ---- orphan: a soft wrapped block whose last row is one short word */
  function checkOrphans(slide, lines, add) {
    const blocks = new Map();
    for (const L of lines) {
      if (L.tilted || /^pre|break-spaces/.test(getComputedStyle(L.el).whiteSpace)) continue;
      let b = L.el; while (b && b !== slide && getComputedStyle(b).display === 'inline') b = b.parentElement;
      (blocks.get(b) || blocks.set(b, []).get(b)).push(L);
    }
    for (const [b, ls] of blocks) {
      const rows = [];
      for (const L of ls) { const r = rows.find(q => Math.abs(q.top - L.area.t) < 8); if (r) r.lines.push(L); else rows.push({ top: L.area.t, lines: [L] }); }
      rows.sort((p, q) => p.top - q.top);
      if (rows.length < 2) continue;
      const text = r => r.lines.map(l => l.text).join(' ').replace(/\s+/g, ' ').trim();
      const width = r => r.lines.map(l => l.ink).reduce(join).r - r.lines.map(l => l.ink).reduce(join).l;
      const last = rows[rows.length - 1], prev = rows[rows.length - 2];
      if (text(last).split(' ').length !== 1 || ls.map(l => l.text).join(' ').split(/\s+/).length < 3) continue;
      const firstLast = last.lines[0].node, lastPrev = prev.lines[prev.lines.length - 1].node;
      const hard = [...b.querySelectorAll('br')].some(br => (lastPrev.compareDocumentPosition(br) & Node.DOCUMENT_POSITION_FOLLOWING) && (br.compareDocumentPosition(firstLast) & Node.DOCUMENT_POSITION_FOLLOWING));
      if (hard) continue;
      if (width(last) > opts.orphanRatio * Math.max(...rows.map(width))) continue;
      add({ el: b, check: 'orphan', severity: 'soft', offset: 20, weight: 0.5, box: last.lines.map(l => l.ink).reduce(join),
        what: `last line is the single word "${text(last)}" (${rows.length} lines)`, suggestion: 'text-wrap: balance on this block, or a non-breaking space before the last two words', short: 'orphan word' });
    }
  }

  /* ---- title-gap: clear space between the heading and the first thing under it (audit() reveals fragments first) */
  const DECOR = '.ring, .bg, .tape, .sticker, .decor, .deco, [data-decor], [data-decorative], [data-overlay], .perf, .sweep';
  function checkTitleGap(slide, comps, add) {
    const h = slide.querySelector('h1, h2.title, .title');
    if (!h || !shown(h, slide)) return;
    const hb = rectOf(h), ct = contentOf(h);
    const textBottom = ct.lines.length ? Math.max(...ct.lines.map(l => l.area.b)) : hb.b;
    const bottom = Math.min(hb.b, textBottom);
    const left = ct.box ? ct.box.l : hb.l, right = ct.box ? ct.box.r : hb.r;
    for (const c of comps) {
      if (c.el === h || c.el.contains(h) || h.contains(c.el) || c.kind !== 'content' || c.rotated || c.el.matches(DECOR) || c.el.closest(DECOR) || c.el.matches(ANIMATED)) continue;
      const v = c.vb || c.box; if (!v) continue;
      if (c.type === 'svg' && wOf(v) >= 1800) continue;
      if (v.t <= hb.t + hOf(hb) / 2 || Math.min(right, v.r) - Math.max(left, v.l) < 4) continue;
      const gap = v.t - bottom;
      if (gap < 0 || gap >= 32) continue;
      const fix = gap < 24, need = 32 - gap;
      add({ el: c.el, check: 'title-gap', severity: fix ? 'fix' : 'soft', offset: need, weight: fix ? 1 : 0.5,
        box: B(Math.max(left, v.l), bottom, Math.min(right, v.r), v.t),
        measured: { gap: r1(gap), heading: describe(h) },
        what: `only ${r1(gap)}px between the bottom of ${describe(h)} and the top of ${describe(c.el)}`,
        suggestion: `move ${describe(c.el)} down by ${Math.ceil(need)}px (or the heading up), for 32px of air`, short: `gap ${Math.round(gap)}px under heading` });
    }
  }

  /* ---- component-overlap: sibling components whose boxes partly overlap */
  function checkOverlaps(slide, comps, add) {
    const cs = comps.filter(c => c.kind === 'content' && !c.rotated && !c.el.closest('svg') && !c.el.matches(ANIMATED));
    const round = c => /50%/.test(c.cs.borderTopLeftRadius) || parseFloat(c.cs.borderTopLeftRadius) >= Math.min(wOf(c.box), hOf(c.box)) / 2 - 1;
    for (let i = 0; i < cs.length; i++) for (let j = i + 1; j < cs.length; j++) {
      const a = cs[i], b = cs[j], s = sect(a.box, b.box);
      if (s.w <= opts.overlapTol || s.h <= opts.overlapTol) continue;
      if (inside(a.box, b.box, opts.overlapTol) || inside(b.box, a.box, opts.overlapTol)) continue;   // nested on purpose
      if (round(a) && round(b)) continue;                                                              // rings and Venn circles
      const share = (s.w * s.h) / Math.min(wOf(a.box) * hOf(a.box), wOf(b.box) * hOf(b.box));
      const soft = a.el.matches('.label') || b.el.matches('.label') || a.type === 'svg' || b.type === 'svg' || round(a) || round(b);
      add({ el: a.el, check: 'component-overlap', severity: soft || share < 0.15 ? 'soft' : 'fix', offset: Math.min(s.w, s.h), weight: soft ? 0.5 : 1,
        box: B(Math.max(a.box.l, b.box.l), Math.max(a.box.t, b.box.t), Math.min(a.box.r, b.box.r), Math.min(a.box.b, b.box.b)),
        measured: { overlap: { w: r1(s.w), h: r1(s.h) }, shareOfSmaller: r1(share), other: b.name },
        what: `${named(a.el)} and ${named(b.el)} overlap by ${r1(s.w)} x ${r1(s.h)}px (${Math.round(share * 100)}% of the smaller)`, suggestion: 'separate them, or nest one inside the other', short: 'components overlap' });
    }
  }

  /* ---- legibility: type size and contrast against what is actually behind the text */
  function backdrop(L, slide) {
    let c = { r: 240, g: 240, b: 240, a: 1 };
    const mk = L.el.closest('.mark');
    const list = document.elementsFromPoint(OX + cxOf(L.ink) * K, OY + cyOf(L.ink) * K).filter(e => slide.contains(e) || e === slide);
    let k = list.findIndex(e => e === L.el || e.contains(L.el));
    let layers;
    if (k >= 0) layers = list.slice(k);
    else { layers = []; for (let n = L.el; n && n !== slide.parentElement; n = n.parentElement) layers.push(n); }
    for (const e of layers.reverse()) {
      const cs = getComputedStyle(e);
      if (cs.backgroundImage !== 'none' && !/^linear-gradient\(\s*(transparent|rgba\(0, 0, 0, 0\))/.test(cs.backgroundImage)) return null;   // gradients: unknown
      const bg = parseColor(cs.backgroundColor);
      if (bg && bg.a > 0) c = over(bg, c, 1);
      if (e === mk) { const hc = hexColor(getComputedStyle(mk).getPropertyValue('--mk')); if (hc) c = hc; }
    }
    return c;
  }
  function checkLegibility(slide, lines, add) {
    const seen = new Set();
    for (const L of lines) {
      if (L.tilted || seen.has(L.el)) continue;
      const cs = getComputedStyle(L.el), fs = parseFloat(cs.fontSize);
      seen.add(L.el);
      if (fs < opts.minFont)
        add({ el: L.el, check: 'small-text', severity: 'soft', offset: opts.minFont - fs, weight: 0.3, box: L.ink,
          measured: { fontSize: r1(fs), min: opts.minFont }, what: `text is ${r1(fs)}px, under the ${opts.minFont}px floor for a projected 1920 stage`, suggestion: `at least ${opts.minFont}px`, short: `${r1(fs)}px text` });
      const bg = backdrop(L, slide); if (!bg) continue;
      let fg0 = parseColor(cs.color); if (!fg0) continue;
      if (fg0.a === 0) { const sw = parseFloat(cs.webkitTextStrokeWidth) || 0; if (sw < 2) continue; fg0 = parseColor(cs.webkitTextStrokeColor); if (!fg0) continue; }   // outlined text: the stroke is the ink
      const fg = over(fg0, bg, effOpacity(L.el));
      const cr = ratio(fg, bg), need = fs >= opts.largeFont || (fs >= 28 && parseInt(cs.fontWeight, 10) >= 700) ? opts.minContrastLarge : opts.minContrast;
      if (cr < need)
        add({ el: L.el, check: 'low-contrast', severity: cr < 3 ? 'soft' : 'info', offset: need - cr, weight: 0.5, box: L.ink,
          measured: { ratio: r1(cr), need, fg: `rgb(${Math.round(fg.r)},${Math.round(fg.g)},${Math.round(fg.b)})`, bg: `rgb(${Math.round(bg.r)},${Math.round(bg.g)},${Math.round(bg.b)})`, opacity: r1(effOpacity(L.el)) },
          what: `contrast ${r1(cr)}:1, wants ${need}:1 (${fs >= opts.largeFont ? 'large' : 'normal'} text, opacity ${r1(effOpacity(L.el))})`, suggestion: 'darker text, less transparency or a lighter background', short: `contrast ${r1(cr)}:1` });
    }
  }

  /* ---- overlays: [data-overlay] marks a sticker that covers content on purpose (see sticker() in tools/lib.py).
     What is under it is exempt from occluded-text, text-collision and component-overlap (handled in those checks).
     The overlay itself must still stay inside the slide, keep its own text inside its boxes, and leave the protected
     elements (heading, act chip, REC, slide number, timecode) uncovered. Its box is the rotated bounding box plus
     opts.overlayBleed for tape and shadow. Stickers are fragments, and audit() shows every fragment first, so this
     measures them where they land. */
  const PROTECTED = 'h1, h2, .statement, .act, .rec, .no, .tc';
  /* ---- cards (prints and stickers) must stay inside the rounded panel frame, 48px in from the slide edge */
  function checkPanelEdge(slide, add) {
    if (!slide.querySelector('.panel')) return;
    for (const ov of slide.querySelectorAll('.print, [data-overlay]')) {
      if (!shown(ov, slide)) continue;
      const r = rectOf(ov);
      const pin = opts.panelInset + opts.panelStroke, pc = Math.max(pin - r.l, pin - r.t, r.r - (W - pin), r.b - (H - pin));
      if (pc > 0)
        add({ el: ov, check: 'panel-crossed', severity: 'fix', offset: pc, box: r, weight: 1.5,
          what: `${describe(ov)} crosses the panel frame by ${r1(pc)}px`, suggestion: 'keep the card inside the 48px panel inset (128 / 1792 margins are safer)', short: `${r1(pc)}px over the frame` });
    }
  }

  function checkOverlays(slide, lines, add) {
    for (const ov of slide.querySelectorAll('[data-overlay]')) {
      if (!shown(ov, slide)) continue;
      const r = rectOf(ov), bl = opts.overlayBleed, box = B(r.l - bl, r.t - bl, r.r + bl, r.b + bl);
      const out = Math.max(-box.l, -box.t, box.r - W, box.b - H);
      if (out > 0)
        add({ el: ov, check: 'overlay-outside', severity: 'fix', offset: out, box, weight: 1.5,
          what: `${describe(ov)} (with tape and shadow) runs ${r1(out)}px outside the 1920 x 1080 slide`, suggestion: 'move the sticker inside the slide frame', short: `${r1(out)}px outside` });
      for (const t of ov.querySelectorAll('*')) {   // its own text: a block whose text is wider or taller than the box it sits in
        if (!t.childNodes.length || ![...t.childNodes].some(c => c.nodeType === 3 && c.data.trim()) || getComputedStyle(t).display === 'inline') continue;
        if (t.scrollWidth > t.clientWidth + 1 || t.scrollHeight > t.clientHeight + 1)
          add({ el: t, check: 'overlay-text-clipped', severity: 'fix', offset: Math.max(t.scrollWidth - t.clientWidth, t.scrollHeight - t.clientHeight), box: rectOf(t), weight: 1.5,
            what: `text in ${describe(t)} does not fit its box inside ${describe(ov)}`, suggestion: 'shorten the caption or widen the sticker', short: 'sticker text clipped' });
      }
      for (const p of slide.querySelectorAll(PROTECTED)) {
        if (ov.contains(p) || !shown(p, slide)) continue;
        // headings and statements are tested line by line (their box is wider than their text); small chrome by its box
        const own = lines.filter(l => p.contains(l.el)).map(l => l.ink);
        const targets = p.matches('.act, .rec, .no, .tc') || !own.length ? [rectOf(p), ...own] : own;
        const hit = targets.map(t => sect(box, t)).filter(q => q.w > 0 && q.h > 0).sort((a, b) => Math.min(b.w, b.h) - Math.min(a.w, a.h))[0];
        if (hit)
          add({ el: ov, check: 'overlay-covers', severity: 'fix', offset: Math.min(hit.w, hit.h), box, weight: 2,
            what: `${describe(ov)} covers ${describe(p)} (overlap ${r1(hit.w)} x ${r1(hit.h)}px, tape and shadow included)`, suggestion: 'move the sticker clear of the heading, act chip, REC mark, slide number and timecode', short: 'covers protected element' });
      }
    }
  }

  // The set that does not depend on stacking and sampling: re-run with fallback fonts for the offline pass.
  function textLayoutChecks(slide, comps, add, lines) {
    checkClipped(slide, lines, add);
    checkHolders(slide, lines, add);
    checkWraps(slide, add);
  }

  // Force one slide to be the only visible one so hit testing sees it, run fn, restore.
  function onlyVisible(slide, fn) {
    const props = ['visibility', 'opacity'];
    slides.forEach(o => (o === slide ? (o.style.setProperty('visibility', 'visible', 'important'), o.style.setProperty('opacity', '1', 'important'))
      : o.style.setProperty('visibility', 'hidden', 'important')));
    try { return fn(); } finally { slides.forEach(o => props.forEach(p => o.style.removeProperty(p))); }
  }

  // Offline fonts: the web fonts come from Google Fonts. Re-run the layout checks with the fallback
  // stacks forced and keep what only breaks then (tagged offline-<check>, soft).
  function offlinePass(main) {
    const fb = document.createElement('style');
    fb.textContent = "html:root{--sans:'Helvetica Neue',Arial,sans-serif;--mono:'SFMono-Regular',Menlo,Consolas,monospace}";
    document.head.appendChild(fb);
    const tmp = [];
    try {
      void stage.offsetWidth; syncScale();
      for (const s of slides) {
        const add = makeAdder(tmp, s), lines = slideText(s);
        textLayoutChecks(s, components(s), add, lines);
        const cont = [];
        checkContainers(s, makeAdder(cont, s));
        tmp.push(...cont.filter(f => f.check === 'overflow'));
      }
    } finally { fb.remove(); void stage.offsetWidth; syncScale(); }
    const had = new Set(main.map(f => f.slide + '|' + f.element + '|' + f.check));
    const out = [], seen = new Set();
    for (const f of tmp) {
      const k = f.slide + '|' + f.element + '|' + f.check;
      if (had.has(k) || seen.has(k)) continue;
      seen.add(k);
      out.push({ ...f, check: 'offline-' + f.check, severity: 'soft', what: 'with fallback fonts only: ' + f.what, score: r1(f.score * 0.3), short: 'offline: ' + (f.short || f.check), offline: true });
    }
    return out;
  }

  /* ---------------------------------------------------------------- audit */
  async function audit(o = {}) {
    Object.assign(opts, o);
    try { await document.fonts.ready; } catch (e) { /* no font loading API */ }
    const body = document.body;
    const hadNoMotion = body.classList.contains('no-motion');
    const frags = [...stage.querySelectorAll('.fragment')].map(el => [el, el.classList.contains('visible')]);
    const st = document.createElement('style');
    st.textContent = '.slide{transform:none!important} #ruler-ov,#ruler-panel,#ruler-tip{visibility:hidden!important}';
    document.head.appendChild(st);
    body.classList.add('no-motion');
    frags.forEach(([el]) => el.classList.add('visible'));
    void stage.offsetWidth;
    syncScale();
    const findings = [], balance = [];
    partnerLog = [];
    const missing = [...['Figtree', 'Roboto Mono']].filter(f => !document.fonts.check(`16px "${f}"`));
    try {
      for (const s of slides) {
        const add = makeAdder(findings, s);
        const comps = components(s);
        checkContainers(s, add);
        checkPartners(s, comps, add);
        checkNearMiss(s, comps, add);
        checkSpacing(s, add);
        const bal = checkMargins(s, comps, add);
        if (bal) balance.push(bal);
        const lines = slideText(s);
        onlyVisible(s, () => checkOcclusion(s, lines, add));
        textLayoutChecks(s, comps, add, lines);
        checkCollisions(s, lines, add);
        checkOrphans(s, lines, add);
        checkOverlaps(s, comps, add);
        checkTitleGap(s, comps, add);
        checkOverlays(s, lines, add); checkPanelEdge(s, add);
        checkLegibility(s, lines, add);
      }
      findings.push(...checkConsistency());
      findings.push(...offlinePass(findings));
    } finally {
      st.remove();
      frags.forEach(([el, v]) => el.classList.toggle('visible', v));
      body.classList.toggle('no-motion', hadNoMotion);
    }
    // the same element flagged for the same thing by two checks: keep the stronger one
    const uniq = [], keyOf = f => f.slide + '|' + f.element + '|' + f.check + '|' + f.what;
    const seen = new Set();
    const partnered = new Set(findings.filter(f => f.check === 'center-on-partner').map(f => f.el));
    for (const f of findings) {
      const k = keyOf(f);
      if (seen.has(k)) continue;
      if (/\((ink|optical)\)/.test(f.check) && partnered.has(f.el)) continue;   // the partner finding says it better
      seen.add(k); uniq.push(f);
    }
    const order = slides.map(s => s.id);
    uniq.sort((a, b) => b.score - a.score);
    const summary = summarize(uniq, balance, order, missing);
    // partners: every label / digit / dot measured against its shape, passing or not
    last = { findings: uniq, balance, partners: partnerLog, summary, opts: { ...opts }, fontsMissing: missing };
    redraw();
    return last;
  }

  function summarize(fs, balance, order, missing) {
    const by = s => fs.filter(f => f.severity === s).length;
    const L = [`Ruler audit: ${fs.length} findings (${by('fix')} fix, ${by('metrics')} font metrics, ${by('soft')} soft, ${by('info')} info). ` +
      `Tolerances: ${Object.entries(opts).map(([k, v]) => `${k} ${v}`).join(', ')}.`];
    if (missing.length) L.push(`WARNING: web fonts not loaded (${missing.join(', ')}), text numbers use fallback fonts.`);
    const kinds = {}; fs.forEach(f => { kinds[f.check] = (kinds[f.check] || 0) + 1; });
    L.push('By check: ' + Object.entries(kinds).sort((a, b) => b[1] - a[1]).map(([k, v]) => `${k} ${v}`).join(', '));
    L.push('', 'Top 15 by visibility:');
    fs.slice(0, 15).forEach(f => L.push(`  ${String(f.score).padStart(5)}  [${f.severity}] #${f.slide}  ${f.element}: ${f.what}${f.suggestion ? '  => ' + f.suggestion : ''}`));
    L.push('', 'By slide:');
    for (const id of order) {
      const list = fs.filter(f => f.slide === id);
      if (!list.length) continue;
      L.push(`#${id}`);
      list.forEach(f => L.push(`  [${f.severity}] ${f.check}: ${f.element}: ${f.what}${f.suggestion ? '  => ' + f.suggestion : ''}${f.note ? '  (' + f.note + ')' : ''}`));
    }
    L.push('', 'Balance of the content group (chrome and title excluded), stage px: left / right whitespace, top / bottom whitespace');
    balance.forEach(b => L.push(`  #${b.slide.padEnd(13)} L ${String(b.left).padStart(6)}  R ${String(b.right).padStart(6)}  (L-R ${String(b.lr).padStart(6)})   T ${String(b.top).padStart(6)}  B ${String(b.bottom).padStart(6)}  (T-B ${String(b.tb).padStart(6)})`));
    return L.join('\n');
  }

  /* ---------------------------------------------------------------- overlay */
  const CSS = `
#ruler-ov{position:fixed;left:50%;top:50%;width:${W}px;height:${H}px;transform-origin:center center;pointer-events:none;z-index:30;font:13px/1.2 Menlo,Consolas,monospace}
#ruler-ov .ln{position:absolute}
#ruler-ov .c{background:rgba(220,0,90,.6)} #ruler-ov .c.v{width:2px;top:0;bottom:0;margin-left:-1px} #ruler-ov .c.h{height:2px;left:0;right:0;margin-top:-1px}
#ruler-ov .m{top:0;bottom:0;width:0;border-left:2px dashed rgba(0,110,255,.7);margin-left:-1px}
#ruler-ov .pi{border:2px dashed rgba(0,150,70,.75);border-radius:44px}
#ruler-ov .rt,#ruler-ov .rl{position:absolute;background-color:rgba(255,255,255,.9);background-repeat:no-repeat;color:#222}
#ruler-ov .rt{left:0;top:0;width:${W}px;height:26px;background-position:left bottom;background-size:100% 26px,100% 13px,100% 6px;
  background-image:repeating-linear-gradient(90deg,#222 0 2px,transparent 2px 100px),repeating-linear-gradient(90deg,#222 0 1px,transparent 1px 50px),repeating-linear-gradient(90deg,#555 0 1px,transparent 1px 10px)}
#ruler-ov .rl{left:0;top:0;width:26px;height:${H}px;background-position:right top;background-size:26px 100%,13px 100%,6px 100%;
  background-image:repeating-linear-gradient(180deg,#222 0 2px,transparent 2px 100px),repeating-linear-gradient(180deg,#222 0 1px,transparent 1px 50px),repeating-linear-gradient(180deg,#555 0 1px,transparent 1px 10px)}
#ruler-ov .tk{position:absolute;font-size:12px;color:#222}
#ruler-ov .fl{position:absolute;outline:3px solid #ff2d55;outline-offset:0;background:rgba(255,45,85,.06)}
#ruler-ov .fl.metrics,#ruler-ov .fl.soft{outline-color:#ff9f0a;outline-style:dashed} #ruler-ov .fl.info{outline-color:#8e8e93;outline-style:dotted}
#ruler-ov .fl b{position:absolute;left:-3px;top:-25px;white-space:nowrap;background:#ff2d55;color:#fff;font:600 15px/1 Menlo,monospace;padding:4px 6px;border-radius:4px}
#ruler-ov .fl.metrics b,#ruler-ov .fl.soft b{background:#c76a00} #ruler-ov .fl.info b{background:#636366}
#ruler-ov .tg{position:absolute;width:18px;height:18px;margin:-9px 0 0 -9px;border:2px solid #ff2d55;border-radius:50%}
#ruler-ov .tg::before,#ruler-ov .tg::after{content:"";position:absolute;background:#ff2d55;left:7px;top:-8px;width:2px;height:30px}
#ruler-ov .tg::after{left:-8px;top:7px;width:30px;height:2px}
#ruler-ov .tl{position:absolute;border:0 dashed #ff2d55}
#ruler-ov .hv{position:absolute;outline:2px solid #00a2ff;background:rgba(0,162,255,.08);display:none}
#ruler-tip{position:fixed;z-index:31;pointer-events:none;background:rgba(20,20,20,.92);color:#fff;font:12px/1.45 Menlo,monospace;padding:6px 9px;border-radius:6px;white-space:pre;display:none}
#ruler-panel{position:fixed;right:12px;top:12px;z-index:32;max-width:min(520px,46vw);max-height:60vh;overflow:auto;background:rgba(20,20,20,.92);color:#f4f4f0;
  font:12px/1.45 Menlo,monospace;padding:10px 12px;border-radius:10px}
#ruler-panel button{font:inherit;margin:0 6px 6px 0;background:#333;color:#fff;border:1px solid #666;border-radius:6px;padding:2px 8px;cursor:pointer}
#ruler-panel .f{margin:3px 0;padding-left:8px;border-left:3px solid #ff2d55} #ruler-panel .f.metrics,#ruler-panel .f.soft{border-color:#ff9f0a} #ruler-panel .f.info{border-color:#8e8e93}
#ruler-panel i{color:#9fd3ff;font-style:normal}
@media print{#ruler-ov,#ruler-tip,#ruler-panel{display:none!important}}`;

  let ov = null, flagsEl = null, hoverEl = null, tip = null, panel = null, on = false, lastT = '', raf = 0;
  const el = (tag, cls, parent, css) => { const e = document.createElement(tag); if (cls) e.className = cls; if (css) Object.assign(e.style, css); if (parent) parent.appendChild(e); return e; };
  const activeSlide = () => slides.find(s => s.classList.contains('is-active')) || slides[0];

  function build() {
    el('style', '', document.head).textContent = CSS;
    ov = el('div', '', document.body); ov.id = 'ruler-ov';
    el('div', 'ln pi', ov, { left: PANEL + 'px', top: PANEL + 'px', width: (W - 2 * PANEL) + 'px', height: (H - 2 * PANEL) + 'px' });
    [ML, MR].forEach(x => el('div', 'ln m', ov, { left: x + 'px' }));
    el('div', 'ln c v', ov, { left: W / 2 + 'px' }); el('div', 'ln c h', ov, { top: H / 2 + 'px' });
    flagsEl = el('div', '', ov);
    hoverEl = el('div', 'hv', ov);
    const rt = el('div', 'rt', ov), rl = el('div', 'rl', ov);
    for (let x = 100; x < W; x += 100) el('span', 'tk', rt, { left: x + 3 + 'px', top: '1px' }).textContent = x;
    for (let y = 100; y < H; y += 100) el('span', 'tk', rl, { left: '1px', top: y + 2 + 'px' }).textContent = y;
    tip = el('div', '', document.body); tip.id = 'ruler-tip';
    panel = el('div', '', document.body); panel.id = 'ruler-panel';
    panel.addEventListener('click', e => e.stopPropagation());
    addEventListener('mousemove', hover);
    for (const s of slides) new MutationObserver(() => on && redraw()).observe(s, { attributes: true, attributeFilter: ['class'] });
  }

  function follow() {
    if (!on) return;
    const t = stage.style.transform;
    if (t !== lastT) { ov.style.transform = t; lastT = t; }
    raf = requestAnimationFrame(follow);
  }

  function redraw() {
    if (!on || !ov) return;
    const s = activeSlide();
    flagsEl.innerHTML = '';
    hoverEl.style.display = 'none'; tip.style.display = 'none';   // hover belongs to the previous slide
    const list = last ? last.findings.filter(f => f.slide === s.id) : [];
    for (const f of list) {
      if (f.box) {
        const d = el('div', 'fl ' + f.severity, flagsEl, { left: f.box.l + 'px', top: f.box.t + 'px', width: wOf(f.box) + 'px', height: hOf(f.box) + 'px' });
        el('b', '', d).textContent = f.short || f.check;
      }
      if (f.mark) {
        el('div', 'tg', flagsEl, { left: f.mark.x + 'px', top: f.mark.y + 'px' });
        if (f.mark.line === 'v') el('div', 'tl', flagsEl, { left: f.mark.x + 'px', top: '0', height: H + 'px', borderLeftWidth: '2px' });
        if (f.mark.line === 'h') el('div', 'tl', flagsEl, { top: f.mark.y + 'px', left: '0', width: W + 'px', borderTopWidth: '2px' });
      }
    }
    const esc = t => String(t).replace(/&/g, '&amp;').replace(/</g, '&lt;');
    panel.innerHTML = `<button data-r="audit">Audit again</button><button data-r="hide">Hide (R)</button><br>` +
      `<b>#${esc(s.id)}</b> ${last ? `${list.length} finding${list.length === 1 ? '' : 's'} (of ${last.findings.length})` : 'not audited yet'}` +
      list.map(f => `<div class="f ${f.severity}">[${f.severity}] ${esc(f.element)}: ${esc(f.what)}${f.suggestion ? `<br><i>${esc(f.suggestion)}</i>` : ''}</div>`).join('');
    panel.querySelector('[data-r=audit]').onclick = e => { e.currentTarget.blur(); audit().then(r => console.log(r.summary)); };
    panel.querySelector('[data-r=hide]').onclick = e => { e.currentTarget.blur(); toggle(false); };
  }

  function hover(e) {
    if (!on) return;
    syncScale();
    const s = activeSlide();
    let t = document.elementsFromPoint(e.clientX, e.clientY).find(n => s.contains(n) && n !== s && !n.closest('aside'));
    if (t && !(t instanceof SVGSVGElement) && t.closest('svg')) t = t.closest('svg');   // shapes report their svg
    while (t && t.ownerSVGElement) t = t.ownerSVGElement;
    if (!t || (t instanceof SVGSVGElement && wOf(rectOf(t)) >= 1800) || t.matches('.panel')) { hoverEl.style.display = 'none'; tip.style.display = 'none'; return; }
    const b = rectOf(t);
    Object.assign(hoverEl.style, { display: 'block', left: b.l + 'px', top: b.t + 'px', width: wOf(b) + 'px', height: hOf(b) + 'px' });
    const f = n => r1(n);
    tip.textContent = `${describe(t)}\nbox  x ${f(b.l)}  y ${f(b.t)}  w ${f(wOf(b))}  h ${f(hOf(b))}\n` +
      `center ${f(cxOf(b))}, ${f(cyOf(b))}   to slide center dx ${f(cxOf(b) - W / 2)} dy ${f(cyOf(b) - H / 2)}\n` +
      `edges  left ${f(b.l)}  right ${f(W - b.r)}  top ${f(b.t)}  bottom ${f(H - b.b)}\n` +
      `margins  left ${f(b.l - ML)}  right ${f(MR - b.r)}`;
    tip.style.display = 'block';
    const x = Math.min(e.clientX + 14, innerWidth - tip.offsetWidth - 8), y = Math.min(e.clientY + 14, innerHeight - tip.offsetHeight - 8);
    tip.style.left = x + 'px'; tip.style.top = y + 'px';
  }

  function toggle(force) {
    if (!ov) build();
    on = force === undefined ? !on : !!force;
    for (const n of [ov, panel]) n.style.display = on ? '' : 'none';
    if (!on) { tip.style.display = 'none'; hoverEl.style.display = 'none'; cancelAnimationFrame(raf); lastT = ''; return on; }
    follow(); redraw();
    return on;
  }

  addEventListener('keydown', e => {
    if (e.metaKey || e.ctrlKey || e.altKey) return;
    if (e.key === 'r' || e.key === 'R') toggle();
  });

  window.ruler = { audit, toggle, opts, DEFAULTS, get last() { return last; }, describe };
  // ?ruler=report: no overlay, the audit result is written into the DOM as JSON for tools/audit.sh
  if (/[?&]ruler=report/.test(location.search)) {
    const out = el('pre', '', document.body); out.id = 'ruler-report'; out.hidden = true;
    audit().then(r => {
      const counts = {}; r.findings.forEach(f => { counts[f.severity] = (counts[f.severity] || 0) + 1; });
      out.textContent = JSON.stringify({ summary: r.summary, counts, fontsMissing: r.fontsMissing, findings: r.findings });
    }, e => { out.textContent = JSON.stringify({ error: String(e && e.stack || e) }); })
      .then(() => document.documentElement.setAttribute('data-ruler', 'done'));
  } else {
    toggle(true);
    audit().then(r => console.log(r.summary));
  }
})();
