"""Shared helpers for the slide files in slides/ and for tools/build.py.

THE SLIDE FILE CONVENTION
-------------------------
Every slide is ONE Python file: slides/NNNN-<id>.py. The files are built in filename order, so the numeric prefix is the
position in the deck (steps of 10; new-slide.py picks a free number between two neighbours). The id comes from the file,
not from its name. A slide file starts with `from lib import *` and declares, at module level:

    ID       = "my-slide"       required. The section id and the URL hash (index.html#my-slide). Unique in the deck.
    ACT      = 2                required. 1 to 5 (sets the motion tokens in css/deck.css; 5 = epilogue and appendix).
    APPENDIX = False            optional. True: "next" never walks into it (End, the timeline and its hash still do).
    SLIDE    = slide(ID, title, inner, notes, cls="", attrs="")     required. The one slide this file produces.

`SLIDE` is made with slide() (hand-written markup), sect() (an act title slide) or meme_slide() (a full-bleed meme beat).
Anything else in the file (local helpers, constants such as MEME_*, data tables) belongs to that slide alone; helpers that
several slides need live in this file instead. The slide's CSS goes in css/slides/<id>.css (rules several slides share go
in css/slides/_shared.css). Do not number the slide yourself: chrome() writes a placeholder that tools/build.py fills in
with the slide's position and the deck total.

Imported with `from lib import *`: Slide, slide, sect, meme_slide, chrome, esc, ic, sticker, quote_card, media,
arrow_defs, apath, SECT_MOTION.
"""

__all__ = ['Slide', 'slide', 'sect', 'meme_slide', 'chrome', 'esc', 'ic', 'sticker', 'quote_card', 'media',
           'arrow_defs', 'apath', 'SECT_MOTION', 'NLM_HARNESS',
           'MEME_TPL', 'meme', 'meme_slide2', 'kbg', 'src', 'khead', 'kslide', 'ksect', 'kstatement', 'kstat', 'kbars',
           'kcards', 'ktable', 'kterm', 'kdemo', 'kversus', 'ksteps']


def esc(s):
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def ic(name, cls="icon"):
    return f'<svg class="{cls}" viewBox="0 0 24 24" aria-hidden="true"><use href="#i-{name}"/></svg>'


def chrome(act, tc):
    # the slide number is filled in by tools/build.py (@@NUM@@ is this slide's position, @@TOTAL@@ the deck size)
    return (f'<div class="panel"></div>\n'
            f'<p class="chip ab act" data-a="fade"><span class="sl">//</span>{act}</p>\n'
            f'<p class="ab no">@@NUM@@ / @@TOTAL@@</p>\n')  # REC and the timecode were dropped for the Noida talk; tc is kept as an argument so slide files need no change


def sticker(file, nw, nh, w, alt, cap, left, top, rot, f=900, delay=0, tape='255, 212, 39'):
    """A meme or post card dropped on the slide by one click (a .fragment). nw x nh is the image's own size, w the width
    it is shown at (keep w within 1.25 x nw). The card is w + 34 wide. data-overlay tells tools/ruler.js that covering
    content is deliberate. f is the click step (data-f): use a number above the slide's other fragments; stickers that share
    f arrive on one click, and delay (ms) staggers them. Never put the word "video" in alt or cap before the #demo slide."""
    return (f'<figure class="sticker fragment" data-overlay data-f="{f}" style="--r:{rot}deg;--d:{delay}ms;--tape:rgba({tape}, .75);'
            f'left:{left}px;top:{top}px;width:{w + 34}px">'
            f'<img src="img/memes/{file}" width="{nw}" height="{nh}" alt="{esc(alt)}"><figcaption>{esc(cap)}</figcaption></figure>\n')


# The NotebookLM art that media() shows for ph == 'NLM' (used by the #meme-harness slide until it has a real meme).
NLM_HARNESS = 'img/notebooklm/same-model-orbs.jpg'


def media(src, ph, alt, left, top, w, h, rot=0, cap='', p=0):
    """A polaroid frame (the bio print look) w x h px of content. src None renders a placeholder labelled ph; otherwise an
    image, or a muted looping autoplay clip when src ends in .mp4 or .webm. Files live in img/memes/."""
    if src is None and ph == 'NLM':
        body = f'<img class="mf nlm" src="{NLM_HARNESS}" width="{w}" height="{h}" style="height:{h}px" alt="{esc(alt)}">'
        lab = ''
    elif src is None:
        body = f'<div class="ph mf" style="height:{h}px"><b>PLACEHOLDER</b><span>{esc(ph)}</span></div>'
        lab = f' aria-label="Placeholder frame: {esc(ph)}. TODO alt text once the real media is set"'
    elif src.endswith(('.mp4', '.webm')):
        body = (f'<video class="mf" src="img/memes/{src}" width="{w}" height="{h}" style="height:{h}px" '
                f'muted loop autoplay playsinline aria-label="{esc(alt)}"></video>')
        lab = ''
    else:
        body = f'<img class="mf" src="img/memes/{src}" width="{w}" height="{h}" style="height:{h}px" alt="{esc(alt)}">'
        lab = ''
    return (f'<figure class="print" style="--r:{rot}deg;--p:{p};left:{left}px;top:{top}px;width:{w + 28}px"{lab}>'
            f'{body}<figcaption>{esc(cap)}</figcaption></figure>\n')


def meme_slide(sid, title, tc, src, ph, alt, cap, notes):
    """A full-bleed meme beat that resets attention between primitives."""
    return slide(sid, title, chrome("Act I · Origins", tc) + media(src, ph, alt, 266, 180, 1360, 680, -1, cap), notes)


def quote_card(text, cap, left, top, w, rot, f):
    """Like sticker(), but a plain text card (no image): dropped by one click. Never put the word "video" in text or cap."""
    return (f'<figure class="sticker fragment" data-overlay data-f="{f}" style="--r:{rot}deg;--d:0ms;--tape:rgba(87, 202, 255, .75);'
            f'left:{left}px;top:{top}px;width:{w + 34}px">'
            f'<div class="qtext">{text}</div><figcaption>{esc(cap)}</figcaption></figure>\n')


def arrow_defs(i):
    return (f'<defs><marker id="{i}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
            f'<path d="M0 0L10 5L0 10z" fill="#1e1e1e"/></marker></defs>')


def apath(d, mid, cls='', k=None):
    kk = f' style="--k:{k}"' if k is not None else ''
    return f'<path class="{cls}" d="{d}" fill="none" stroke="#1e1e1e" stroke-width="5" marker-end="url(#{mid})"{kk}/>'


class Slide:
    """What a slide file produces (see the convention at the top). tools/build.py turns it into a <section>."""

    def __init__(self, sid, title, inner, notes, cls="", attrs=""):
        self.sid, self.title, self.inner, self.notes, self.cls, self.attrs = sid, title, inner, notes, cls, attrs

    def render(self, act, appendix=False):
        c = f' {self.cls}' if self.cls else ''
        app = ' data-appendix' if appendix else ''
        a = f' {self.attrs}' if self.attrs else ''
        return (f'<section class="slide{c}" id="{self.sid}" data-act="{act}"{app}{a} data-title="{esc(self.title)}">\n{self.inner}'
                f'<aside class="notes">\n{esc(self.notes.strip())}\n</aside>\n</section>')


def slide(sid, title, inner, notes, cls="", attrs=""):
    """attrs: extra attributes for the <section>, e.g. data-iris="x,y" (where the iris transition opens from, in stage px)."""
    return Slide(sid, title, inner, notes, cls, attrs)


# How each act slide arrives: (number entrance, title attribute, subtitle entrance). Each act also has its own
# tokens in css/deck.css, so the same vocabulary feels calmer or harder as the talk goes on.
SECT_MOTION = {'act1': ('mask', 'data-a="rise"', 'fade'),                    # I: a quiet wipe, the title rises
                'act2': ('spring', 'data-split="words"', 'rise'),             # II: number springs in, title words pop one by one
                'act3': ('zoom', 'data-a="blur"', 'fade'),                    # III: slow push in, title resolves out of blur
                'act4': ('stamp', 'data-a="flip"', 'type')}                   # IV: number slams down, title flips in


def sect(sid, color, num, title, sub, art, notes):
    na, ta, sa = SECT_MOTION[sid]
    inner = (f'<p class="ab bignum" data-a="{na}" style="left:128px;top:120px">{num}</p>\n'
             f'<div class="ab sect-text" style="left:128px;bottom:150px;width:960px">\n'
             f'  <h2 {ta} style="--i:2;font-size:120px">{title}</h2>\n'
             f'  <p class="mono" data-a="{sa}" style="--i:4;font-size:32px">{sub}</p>\n</div>\n'
             f'{art}')
    return slide(sid, title, inner, notes, f"bg-{color}")


# ======================================================================================================================
# KIT: the components behind "Scaling open models" (and any deck built on this framework from now on).
# Every component returns markup for one slide, laid out on the 1920x1080 stage, with motion from the act tokens.
# Styles live in css/slides/_kit.css. Rule of the kit: few words, one idea per slide, a visual does the talking.
# ======================================================================================================================

# --------------------------------------------------------------------------------------------------- meme library
# Template images live in img/memes/templates/ (credits in img/memes/SOURCES.md). Each template lists its caption boxes
# as (x%, y%, w%, h%, style, size) of the image. style: "imp" white outlined capitals (classic), "ink" dark text on a
# light panel, "sub" yellow film subtitle. size is the font size in % of the meme's width (cqw). Add a template by
# dropping the png in the folder and one line here; meme() and meme_slide2() do the rest.
MEME_TPL = {
    'drake':                ('drake.png', 962, 960, [(50, 2, 49, 46, 'ink', 5.2), (50, 52, 49, 46, 'ink', 5.2)]),
    'distracted-boyfriend': ('distracted-boyfriend.png', 962, 640, [(6, 64, 34, 20, 'imp', 4.4), (40, 40, 30, 18, 'imp', 4.4), (70, 34, 29, 18, 'imp', 4.4)]),
    'disaster-girl':        ('disaster-girl.png', 962, 720, [(2, 2, 96, 20, 'imp', 5.6), (2, 80, 96, 18, 'imp', 5.6)]),
    'two-buttons':          ('two-buttons.png', 891, 1347, [(8, 12, 28, 14, 'ink', 4.4, -14), (44, 6, 30, 14, 'ink', 4.4, -14), (2, 82, 96, 14, 'imp', 6.2)]),
    'this-is-fine':         ('this-is-fine.png', 962, 468, [(2, 2, 48, 30, 'imp', 4.4)]),
    'trade-offer':          ('trade-offer.png', 959, 1252, [(2, 24, 46, 16, 'imp', 5.4), (52, 24, 46, 16, 'imp', 5.4)]),
    'always-has-been':      ('always-has-been.png', 962, 540, [(8, 4, 56, 16, 'imp', 4.6), (56, 78, 42, 18, 'imp', 4.6)]),
    'expanding-brain':      ('expanding-brain.png', 926, 1297, [(2, 1, 45, 23, 'ink', 5.4), (2, 26, 45, 23, 'ink', 5.4), (2, 51, 45, 22, 'ink', 5.4), (2, 75, 45, 23, 'ink', 5.4)]),
    'uno-draw-25':          ('uno-draw-25.png', 962, 950, [(10, 24, 32, 26, 'ink', 4.2, -8), (52, 2, 46, 14, 'imp', 5.2)]),
    'paisa-double':         ('paisa-double.png', 962, 406, [(2, 2, 96, 22, 'imp', 4.2)]),
    'scheme-nahi':          ('scheme-nahi.png', 962, 538, [(2, 2, 96, 22, 'imp', 4.4)]),
}


def meme(tpl, caps, left, top, w, rot=0, cap='', f=None, d=0, p=0):
    """A captioned meme as a taped print. caps: one string per caption box of the template ('' leaves a box empty).
    f: a click step (the meme lands on that click); without f it lands on its own (p staggers several prints)."""
    file, nw, nh, boxes = MEME_TPL[tpl]
    spans = ''
    for (b, c) in zip(boxes, caps):
        if not c:
            continue
        x, y, bw, bh, style, size = b[:6]
        r = b[6] if len(b) > 6 else 0
        spans += (f'<span class="mcap m-{style}" style="left:{x}%;top:{y}%;width:{bw}%;height:{bh}%;font-size:{size}cqw;'
                  f'rotate:{r}deg">{c}</span>')
    h = round(w * nh / nw)
    fr = f' fragment" data-overlay data-f="{f}' if f is not None else ''
    return (f'<figure class="print kmeme{fr}" style="--r:{rot}deg;--p:{p};--d:{d}ms;left:{left}px;top:{top}px;width:{w + 28}px">'
            f'<div class="mwrap" style="height:{h}px"><img src="img/memes/templates/{file}" width="{nw}" height="{nh}" alt="">{spans}</div>'
            f'<figcaption>{esc(cap)}</figcaption></figure>\n')


def meme_slide2(sid, title, act, tc, tpl, caps, notes, cap='', side=None, maxh=690, maxw=1400):
    """A meme beat: one captioned meme, centred and as large as fits. side: optional (heading html, line) shown on the
    left, which moves the meme to the right."""
    _, nw, nh, _ = MEME_TPL[tpl]
    room_w = 940 if side else maxw
    w = min(room_w, round(maxh * nw / nh))
    h = round(w * nh / nw)
    left = (1920 - (w + 28)) // 2 if not side else 1792 - (w + 28)
    top = max(150, (1080 - (h + 76)) // 2 + 10)
    s = ''
    if side:
        s = (f'<div class="ab kside" style="left:128px;top:300px;width:{left - 200}px"><h2 data-split="words">{side[0]}</h2>'
             f'<p class="lede" data-a="fade" style="--i:6">{side[1]}</p></div>\n')
    return slide(sid, title, chrome(act, tc) + kbg() + s + meme(tpl, caps, left, top, w, -1.2, cap), notes, 'kit')


# --------------------------------------------------------------------------------------------------- building blocks
def kbg(v='violet'):
    """The moving glow behind a kit slide (violet, green or orange)."""
    return f'<div class="kbg kbg-{v}" aria-hidden="true"></div>\n'


def src(text):
    """The source line at the foot of a slide. Every number on a slide names its source here."""
    return f'<p class="ab ksrc" data-a="fade" style="--i:12">{text}</p>\n'


def khead(html, sub='', top=190, size=84, i=0, w=1660):
    s = f'<p class="lede ksub" data-a="fade" style="--i:{i + 4}">{sub}</p>' if sub else ''
    return (f'<div class="ab khead" style="left:128px;top:{top}px;width:{w}px"><h2 data-split="words" style="font-size:{size}px;--i:{i}">{html}</h2>{s}</div>\n')


def kslide(sid, title, act, tc, inner, notes, glow='violet', cls=''):
    return slide(sid, title, chrome(act, tc) + kbg(glow) + inner, notes, ('kit ' + cls).strip())


# --------------------------------------------------------------------------------------------------- slide types
def ksect(sid, act, num, title, sub, notes, motion=('spring', 'data-split="words"', 'rise'), glow='violet'):
    """An act title: a huge outlined number, the act's name, one line under it."""
    na, ta, sa = motion
    inner = (f'<p class="ab kbignum" data-a="{na}" style="left:128px;top:166px;font-size:380px;letter-spacing:-12px">{num}</p>\n'
             f'<div class="ab sect-text" style="left:128px;bottom:212px;width:1500px">\n'
             f'  <h2 {ta} style="--i:2;font-size:132px">{title}</h2>\n'
             f'  <p class="mono" data-a="{sa}" style="--i:5;font-size:34px;color:var(--blue)">{sub}</p>\n</div>\n')
    return slide(sid, title, chrome(act, '') + kbg(glow) + inner, notes, 'kit ksect')


def kstatement(sid, title, act, tc, html, notes, sub='', source='', glow='violet', size=120):
    """One sentence, huge. Words arrive one by one. sub: a quieter line under it (lands on the first click)."""
    s = f'<p class="lede kst-sub fragment bx" data-f="1">{sub}</p>' if sub else ''
    inner = (f'<div class="ab kst" style="left:128px;top:0;width:1664px;height:1080px">'
             f'<p class="statement" data-split="words" style="font-size:{size}px">{html}</p>{s}</div>\n') + (src(source) if source else '')
    return kslide(sid, title, act, tc, inner, notes, glow, 'kstate')


def kstat(sid, title, act, tc, big, line, source, notes, kicker='', tone='violet', size=300):
    """One number fills the slide. big may hold a <small> unit. line says what the number means, in a few words."""
    k = f'<p class="ab mono kkick" data-a="fade" style="--i:0">{kicker}</p>\n' if kicker else ''
    inner = (k + f'<p class="ab kbig k-{tone}" data-a="stamp" style="--i:1;font-size:{size}px">{big}</p>\n'
             f'<p class="ab lede kline" data-a="rise" style="--i:4">{line}</p>\n' + src(source))
    return kslide(sid, title, act, tc, inner, notes, 'green' if tone == 'green' else 'violet', 'kstat')


def kbars(sid, title, act, tc, head, rows, source, notes, sub='', maxv=None, top=330, rowh=None, wbar=1080, unit=''):
    """Horizontal bars that grow in one after another. rows: (label, value, shown text, tone, note).
    tone: open (violet), win (green), closed (grey), warn (orange)."""
    mx = maxv or max(r[1] for r in rows)
    n = len(rows)
    rh = rowh or min(92, (860 - top) // n)
    out = ''
    for k, (lab, v, txt, tone, note) in enumerate(rows):
        wpx = max(6, round(wbar * v / mx))
        out += (f'<div class="ab krow" style="left:128px;top:{top + k * rh}px;height:{rh - 14}px;--i:{k + 2}">'
                f'<span class="kl" data-a="fade" style="--i:{k + 2}">{lab}</span>'
                f'<span class="kb k-{tone}" data-a="grow" style="--i:{k + 2};width:{wpx}px"></span>'
                f'<span class="kv" data-a="pop" style="--i:{k + 4}">{txt}</span>'
                + (f'<span class="kn">{note}</span>' if note else '') + '</div>\n')
    return kslide(sid, title, act, tc, khead(head, sub, size=72) + out + src(source), notes, cls='kbarsl')


def kcards(sid, title, act, tc, head, cards, source, notes, sub='', top=380, frag=False):
    """2 to 4 cards in a row: (big, title, body, tone). big is a number, a word or an emoji-free glyph. frag: one click each."""
    n = len(cards)
    gap = 40
    w = (1664 - gap * (n - 1)) // n
    out = ''
    for k, (big, t, b, tone) in enumerate(cards):
        fr = f' fragment bx" data-f="{k + 1}' if frag else f'" data-a="rise" style="--i:{k + 2}'
        st = f' style="left:{128 + k * (w + gap)}px;top:{top}px;width:{w}px"' if frag else ''
        pos = f'left:{128 + k * (w + gap)}px;top:{top}px;width:{w}px'
        if frag:
            out += (f'<div class="ab kcard k-{tone} fragment bx" data-f="{k + 1}" style="{pos}">'
                    f'<p class="kcb">{big}</p><h3>{t}</h3><p class="kcp">{b}</p></div>\n')
        else:
            out += (f'<div class="ab kcard k-{tone}" data-a="rise" style="--i:{k + 2};{pos}">'
                    f'<p class="kcb">{big}</p><h3>{t}</h3><p class="kcp">{b}</p></div>\n')
    return kslide(sid, title, act, tc, khead(head, sub, size=72) + out + (src(source) if source else ''), notes)


def ktable(sid, title, act, tc, head, cols, rows, source, notes, sub='', hl=None, widths=None, top=350):
    """A small table, rows rise in. hl: index of the column to light up (the answer)."""
    n = len(cols)
    widths = widths or [1664 // n] * n
    tpl = ' '.join(f'{x}px' for x in widths)
    hd = ''.join(f'<span class="{"hl" if k == hl else ""}">{c}</span>' for k, c in enumerate(cols))
    body = ''
    for r, row in enumerate(rows):
        body += (f'<div class="ktr" data-a="rise" style="--i:{r + 3};grid-template-columns:{tpl}">' +
                 ''.join(f'<span class="{"hl" if k == hl else ""}">{c}</span>' for k, c in enumerate(row)) + '</div>')
    inner = (khead(head, sub, size=72) + f'<div class="ab ktab" style="left:128px;top:{top}px;width:1664px">'
             f'<div class="ktr kth" data-a="fade" style="--i:2;grid-template-columns:{tpl}">{hd}</div>{body}</div>\n' + src(source))
    return kslide(sid, title, act, tc, inner, notes)


def kterm(lines, left, top, w, title='terminal', i=2, a='rise', size=34):
    """A terminal window. lines: strings; a line that starts with '$ ' gets a green prompt, '# ' is a dim comment."""
    body = ''
    for k, ln in enumerate(lines):
        if ln.startswith('$ '):
            body += f'<p class="tl" data-a="type" style="--i:{i + 1 + k}"><b>$</b> {esc(ln[2:])}</p>'
        elif ln.startswith('# '):
            body += f'<p class="tl tc2" data-a="fade" style="--i:{i + 1 + k}">{esc(ln)}</p>'
        else:
            body += f'<p class="tl" data-a="fade" style="--i:{i + 1 + k}">{esc(ln)}</p>'
    return (f'<div class="ab kterm" data-a="{a}" style="--i:{i};left:{left}px;top:{top}px;width:{w}px;font-size:{size}px">'
            f'<p class="kbar"><i></i><i></i><i></i><span>{esc(title)}</span></p>{body}</div>\n')


def kdemo(sid, title, act, tc, n, what, show, prompts, notes, setup=''):
    """A TERMINAL DEMO card for the speaker: huge label, what to run, what to point at, and the exact prompts.
    prompts: (label, prompt text). show: short lines of what the room should notice."""
    sh = ''.join(f'<li data-a="left" style="--i:{k + 4}">{s}</li>' for k, s in enumerate(show))
    pr = ''.join(f'<div class="kprompt" data-a="rise" style="--i:{k + 6}"><b>{esc(lab)}</b><p>{esc(t)}</p></div>'
                 for k, (lab, t) in enumerate(prompts))
    su = f'<p class="mono kdsetup" data-a="fade" style="--i:3">{setup}</p>' if setup else ''
    inner = (f'<p class="ab kdemo-n" data-a="stamp" style="--i:0">DEMO {n}</p>\n'
             f'<p class="ab kdemo-t" data-a="mask" style="--i:1">TERMINAL DEMO<i class="cur"></i></p>\n'
             f'<div class="ab kdemo-l" style="left:128px;top:400px;width:720px"><h3 data-a="rise" style="--i:2">{what}</h3>{su}<ul>{sh}</ul></div>\n'
             f'<div class="ab kdemo-r" style="left:900px;top:400px;width:892px">{pr}</div>\n')
    return kslide(sid, title, act, tc, inner, notes, 'green', 'kdemo')


def kversus(sid, title, act, tc, head, left, right, source, notes, sub='', mid='vs'):
    """Two numbers side by side. left/right: (big, label, tone)."""
    def side(x, d, k):
        big, lab, tone = d
        return (f'<div class="ab kvs k-{tone}" data-a="{"left" if k == 0 else "right"}" style="--i:{2 + k * 3};left:{x}px;top:380px;width:760px">'
                f'<p class="kvb">{big}</p><p class="kvl">{lab}</p></div>\n')
    inner = (khead(head, sub, size=72) + side(128, left, 0) + f'<p class="ab kvmid" data-a="pop" style="--i:4">{mid}</p>\n'
             + side(1032, right, 1) + src(source))
    return kslide(sid, title, act, tc, inner, notes)


def ksteps(sid, title, act, tc, head, steps, source, notes, sub='', frag=True):
    """A timeline: (when, what, tone). Each step lands on a click when frag is True."""
    n = len(steps)
    w = (1664 - 30 * (n - 1)) // n
    out = f'<div class="ab kline-axis" data-a="grow" style="--i:2;left:128px;top:560px;width:1664px"></div>\n'
    for k, (when, what, tone) in enumerate(steps):
        x = 128 + k * (w + 30)
        cls = f'fragment bx" data-f="{k + 1}' if frag else f'" data-a="rise'
        out += (f'<div class="ab kstep k-{tone} {cls}" style="--i:{k + 3};left:{x}px;top:500px;width:{w}px">'
                f'<i></i><p class="mono">{when}</p><h3>{what}</h3></div>\n')
    return kslide(sid, title, act, tc, khead(head, sub, size=72) + out + src(source), notes)
