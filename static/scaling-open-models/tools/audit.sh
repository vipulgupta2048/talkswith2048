#!/usr/bin/env bash
# Headless layout audit: runs tools/ruler.js in Chrome and prints the report.
#   tools/audit.sh [base-url]        default http://localhost:8765/
#   tools/audit.sh --json            print the raw JSON instead of the readable summary
# Exit code: 0 no "fix" findings, 1 fix findings, 2 could not run (server down, Chrome missing, no result).
# Known, deliberate fix findings are listed in tools/audit-known.txt ("slide check", one per line) and do not fail the run.
# Needs: the deck served (python3 -m http.server 8765), Google Chrome, python3. Installs nothing.
# Env: CHROME (binary path), RULER_TMP (where the throwaway profile goes, default $TMPDIR).
set -u
JSON=0; BASE="http://localhost:8765/"
for a in "$@"; do case "$a" in --json) JSON=1 ;; *) BASE="$a" ;; esac; done
BASE="${BASE%/}/"
CHROME="${CHROME:-/Applications/Google Chrome.app/Contents/MacOS/Google Chrome}"
[ -x "$CHROME" ] || { echo "audit: Chrome not found at $CHROME (set CHROME=/path/to/chrome)" >&2; exit 2; }
curl -sf -o /dev/null --max-time 5 "${BASE}index.html" || { echo "audit: nothing is serving ${BASE}index.html. Start it: cd $(cd "$(dirname "$0")/.." && pwd) && python3 -m http.server 8765" >&2; exit 2; }
PROFILE="$(mktemp -d "${RULER_TMP:-${TMPDIR:-/tmp}}/ruler-profile.XXXXXX")" || exit 2
trap 'rm -rf "$PROFILE"' EXIT
DOM="$PROFILE/dom.html"
"$CHROME" --headless=new --disable-gpu --no-first-run --no-default-browser-check --hide-scrollbars \
  --user-data-dir="$PROFILE/data" --window-size=1920,1080 --virtual-time-budget=30000 \
  --dump-dom "${BASE}index.html?ruler=report" > "$DOM" 2> "$PROFILE/err.txt"
python3 -I - "$DOM" "$JSON" "$(dirname "$0")/audit-known.txt" <<'PY'
import sys, json, html
from html.parser import HTMLParser
dom, as_json, known_file = sys.argv[1], sys.argv[2] == '1', sys.argv[3]
class P(HTMLParser):
    def __init__(s): super().__init__(); s.on = False; s.buf = []
    def handle_starttag(s, t, a):
        if t == 'pre' and ('id', 'ruler-report') in a: s.on = True
    def handle_endtag(s, t):
        if t == 'pre': s.on = False
    def handle_data(s, d):
        if s.on: s.buf.append(d)
p = P(); p.feed(open(dom, encoding='utf-8', errors='replace').read())
raw = ''.join(p.buf).strip()
if not raw:
    print('audit: Chrome ran but the page produced no ruler result (did the page load? is ?ruler=report supported by this index.html?)', file=sys.stderr); sys.exit(2)
r = json.loads(raw)
if 'error' in r:
    print('audit: the harness threw: ' + r['error'], file=sys.stderr); sys.exit(2)
if as_json: print(json.dumps(r, indent=1))
else: print(r['summary'])
c = r['counts']
out = (lambda *a: print(*a, file=sys.stderr)) if as_json else print  # keep stdout pure JSON in --json mode
known = set()
try:
    for ln in open(known_file):
        ln = ln.split('#')[0].strip()
        if ln: known.add(tuple(ln.split(None, 1)))
except OSError:
    pass
fixes = [f for f in r['findings'] if f['severity'] == 'fix']
open_fixes = [f for f in fixes if (f['slide'], f['check']) not in known]
out('\nSEVERITY  fix %d  metrics %d  soft %d  info %d  (total %d)' % (c.get('fix', 0), c.get('metrics', 0), c.get('soft', 0), c.get('info', 0), len(r['findings'])))
if known and len(open_fixes) != len(fixes): out('%d fix finding(s) are listed in tools/audit-known.txt and do not fail the run.' % (len(fixes) - len(open_fixes)))
if r.get('fontsMissing'): out('WARNING: fonts not loaded in headless Chrome: ' + ', '.join(r['fontsMissing']))
sys.exit(1 if open_fixes else 0)
PY
