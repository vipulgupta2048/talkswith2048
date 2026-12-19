#!/usr/bin/env bash
# Screenshots of every slide at 1920x1080 in headless Chrome, plus one contact sheet per mode.
#   tools/shots.sh [out-dir] [base-url]     default out-dir $TMPDIR/lch-shots, default url http://localhost:8765/
# Two modes, each in its own folder under out-dir:
#   still/   the resting state (index.html?still: motion off, every fragment of the slide shown, no player bar)
#   motion/  motion on, captured after the entrance has played (about 8 seconds of virtual time, fragments NOT shown)
# Compare the two per slide: they should match apart from fragments and running loops. A difference elsewhere
# means the base CSS of that slide is not its final state (see "no-motion contract" in css/deck.css).
# Needs the deck served (python3 -m http.server 8765), Google Chrome and python3 with PIL. Installs nothing.
# Output never goes into the repo. Env: CHROME (binary), SHOT_JOBS (parallel Chromes, default 1: with several at once the entrances sometimes do not finish before the capture), SHOT_BUDGET (ms, default 8000),
# SHOT_ONLY="reveal bio" (only those slide ids; the contact sheets then include whatever is already in out-dir).
set -u
HERE="$(cd "$(dirname "$0")/.." && pwd)"
OUT="${1:-${TMPDIR:-/tmp}/lch-shots}"
BASE="${2:-http://localhost:8765/}"; BASE="${BASE%/}/"
CHROME="${CHROME:-/Applications/Google Chrome.app/Contents/MacOS/Google Chrome}"
JOBS="${SHOT_JOBS:-1}"; BUDGET="${SHOT_BUDGET:-8000}"
[ -x "$CHROME" ] || { echo "shots: Chrome not found at $CHROME (set CHROME=/path/to/chrome)" >&2; exit 2; }
curl -sf -o /dev/null --max-time 5 "${BASE}index.html" || { echo "shots: nothing is serving ${BASE}index.html. Start it: cd $HERE && python3 -m http.server 8765" >&2; exit 2; }
mkdir -p "$OUT/still" "$OUT/motion" || exit 2
TMP="$(mktemp -d "${TMPDIR:-/tmp}/lch-shots-profile.XXXXXX")" || exit 2
trap 'rm -rf "$TMP"' EXIT
# slide ids in deck order, read from the page the server is serving
IDS="$(curl -sf "${BASE}index.html" | python3 -I -c 'import re,sys; print(" ".join(re.findall(r"<section class=\"slide[^\"]*\" id=\"([^\"]+)\"", sys.stdin.read())))')"
[ -n "$IDS" ] || { echo "shots: no slides found in ${BASE}index.html" >&2; exit 2; }
shoot() {  # shoot <mode> <n> <id>
  local mode="$1" n="$2" id="$3" q="" f
  [ "$mode" = still ] && q="?still"
  f="$OUT/$mode/$(printf '%02d' "$n")-$id.png"
  "$CHROME" --headless=new --disable-gpu --no-first-run --no-default-browser-check --hide-scrollbars \
    --user-data-dir="$TMP/$mode-$id" --window-size=1920,1080 --virtual-time-budget="$BUDGET" --run-all-compositor-stages-before-draw \
    --screenshot="$f" "${BASE}index.html${q}#${id}" >/dev/null 2>&1 || echo "shots: Chrome failed on $mode $id" >&2
}
export -f shoot; export CHROME TMP OUT BASE BUDGET
n=0; JOBLIST=""
for id in $IDS; do n=$((n+1)); [ -n "${SHOT_ONLY:-}" ] && case " $SHOT_ONLY " in *" $id "*) ;; *) continue ;; esac; JOBLIST+="still $n $id"$'\n'"motion $n $id"$'\n'; done
printf '%s' "$JOBLIST" | xargs -P "$JOBS" -L 1 bash -c 'shoot "$@"' _
python3 - "$OUT" <<'PY'
import sys, glob, os
from PIL import Image, ImageDraw
out = sys.argv[1]
for mode in ('still', 'motion'):
    files = sorted(glob.glob(os.path.join(out, mode, '[0-9][0-9]-*.png')))
    if not files: continue
    cols, tw, th = 4, 480, 270
    rows = (len(files) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * tw, rows * (th + 22)), '#222')
    d = ImageDraw.Draw(sheet)
    for i, f in enumerate(files):
        im = Image.open(f).convert('RGB')
        if im.size != (1920, 1080): print('shots: %s is %dx%d, not 1920x1080' % (os.path.basename(f), *im.size), file=sys.stderr)
        x, y = (i % cols) * tw, (i // cols) * (th + 22)
        sheet.paste(im.resize((tw, th), Image.LANCZOS), (x, y + 22))
        d.text((x + 6, y + 5), os.path.basename(f)[:-4], fill='#fff')
    p = os.path.join(out, 'contact-%s.png' % mode); sheet.save(p); print(p)
PY
echo "shots: $n slides, still and motion, in $OUT"
