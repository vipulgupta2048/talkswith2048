"""The page around the slides: the icon sprite, the <head> and the controls. Used by tools/build.py.
Page-level changes (a new icon symbol, a <link>, the help text) are edits to this file, not to a slide."""

SPRITE = '''<svg width="0" height="0" style="position:absolute" aria-hidden="true">
  <symbol id="i-code" viewBox="0 0 24 24"><path d="M8 7l-5 5 5 5M16 7l5 5-5 5M14 4l-4 16"/></symbol>
  <symbol id="i-chat" viewBox="0 0 24 24"><path d="M4 5h16v11H10l-6 4z"/></symbol>
  <symbol id="i-wrench" viewBox="0 0 24 24"><path d="M14.5 3.5a5 5 0 0 0-4.6 6.9L3.5 16.8 7.2 20.5l6.4-6.4a5 5 0 0 0 6.9-4.6l-3 3-3.3-.9-.9-3.3z"/></symbol>
  <symbol id="i-book" viewBox="0 0 24 24"><path d="M12 6c-2-1.5-5-2-8-2v14c3 0 6 .5 8 2 2-1.5 5-2 8-2V4c-3 0-6 .5-8 2zM12 6v14"/></symbol>
  <symbol id="i-chart" viewBox="0 0 24 24"><path d="M5 20V11M11 20V5M17 20v-7M3 20h18"/></symbol>
  <symbol id="i-clock" viewBox="0 0 24 24"><circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/></symbol>
  <symbol id="i-play" viewBox="0 0 24 24"><path d="M7 4.5l12.5 7.5L7 19.5z"/></symbol>
  <symbol id="i-check" viewBox="0 0 24 24"><path d="M4 12.5l5 5L20 6.5"/></symbol>
  <symbol id="i-bolt" viewBox="0 0 24 24"><path d="M13 2L4 14h7l-1 8 9-12h-7z"/></symbol>
  <symbol id="i-pause" viewBox="0 0 24 24"><path d="M8 5v14M16 5v14"/></symbol>
  <symbol id="i-image" viewBox="0 0 24 24"><rect x="3" y="5" width="18" height="14" rx="2"/><circle cx="15.5" cy="9.5" r="1.5"/><path d="M3 17l5-5 4 4 3-3 6 5"/></symbol>
  <symbol id="i-wave" viewBox="0 0 24 24"><path d="M4 10v4M8 7v10M12 4v16M16 8v8M20 11v2"/></symbol>
  <symbol id="i-layers" viewBox="0 0 24 24"><path d="M12 3l9 5-9 5-9-5zM3 13l9 5 9-5"/></symbol>
</svg>'''


HEAD = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Scaling open models for any workload</title>
<meta name="claude:search" content="A 55-slide animated talk deck on open AI models, coding-agent harnesses, the Qwen model family and what agent work costs in rupees. Dark slides with violet and green accents, bar charts, terminal demo slides and meme cards. Step through with arrow keys or clicks, like a reveal.js or Keynote presentation.">
<meta name="description" content="Scaling open models for any workload: a hand-coded HTML slide deck by Vipul Gupta, on why open models plus a good harness cost rupees, not dollars. Click or use the arrow keys; speaker notes open with N.">
<link rel="preload" href="fonts/figtree-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="fonts/roboto-mono-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="fonts/fonts.css">
<link rel="stylesheet" href="css/deck.css">
<link rel="stylesheet" href="css/slides.css">
</head>
<body>
{SPRITE}
<main class="viewport">
<div class="stage">

'''


TAIL = '''

</div>
</main>

<nav class="ui" aria-label="Deck controls">
  <button type="button" data-act="prev" aria-label="Previous">&#8592;</button>
  <button type="button" data-act="next" aria-label="Next">&#8594;</button>
  <div class="track"></div>
  <span class="time">00:00</span>
  <button type="button" data-act="motion">Motion on</button>
  <button type="button" data-act="notes">Notes</button>
  <button type="button" data-act="full">Full screen</button>
</nav>
<div class="notes-pane" aria-live="polite"></div>
<div class="help">→ / space / click  next<br>←  back<br>N  speaker notes<br>S  speaker window<br>M  motion on/off<br>F  full screen<br>B  blank screen<br>?  this help</div>

<script src="js/deck.js"></script>
<script>/* dev only: index.html?ruler loads tools/ruler.js (layout audit and overlay, R toggles it). Without ?ruler nothing loads. */
if (/[?&]ruler(=|&|$)/.test(location.search)) { const s = document.createElement('script'); s.src = 'tools/ruler.js'; document.head.appendChild(s); }</script>
</body>
</html>
'''
