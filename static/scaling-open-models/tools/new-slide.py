#!/usr/bin/env python3
"""Scaffold a slide: slides/NNNN-<id>.py and an empty css/slides/<id>.css, then run tools/build.py.

    python3 tools/new-slide.py <id> [--after <id>] [--act N] [--title "Slide title"]

The file gets the next free numeric prefix between its neighbours (nothing else is renamed): after <id> and before the
slide that follows it, or at the very end without --after. --act defaults to the act of the slide it follows.
"""
import argparse
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TEMPLATE = '''"""Slide #{sid}."""
from lib import *

ID = "{sid}"
ACT = {act}
APPENDIX = False

SLIDE = slide(ID, "{title}", chrome("Act {roman}", "T+00:00") + \'\'\'<h2 class="ab title" data-a="rise">{title}</h2>
<p class="ab lede" data-a="fade" style="--i:2;left:128px;top:300px;width:1200px">Replace me.</p>
\'\'\', \'\'\'NOTES (T+00:00, about 30 seconds). What to say, what to click.

CLICKS: none.

DEMO: none.\'\'\')
'''
ROMAN = {1: 'I', 2: 'II', 3: 'III', 4: 'IV', 5: 'V'}


def existing():
    out = []
    for p in sorted((ROOT / 'slides').glob('*.py')):
        m = re.match(r'(\d+)-', p.name)
        if not m or p.name.startswith('_'):
            continue
        t = p.read_text(encoding='utf-8', errors='replace')
        i = re.search(r'^ID\s*=\s*["\']([^"\']+)["\']', t, re.M)
        a = re.search(r'^ACT\s*=\s*(\d)', t, re.M)
        out.append((int(m.group(1)), p.name, i.group(1) if i else None, int(a.group(1)) if a else None))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('id')
    ap.add_argument('--after')
    ap.add_argument('--act', type=int)
    ap.add_argument('--title')
    ap.add_argument('--no-build', action='store_true')
    a = ap.parse_args()
    if not re.fullmatch(r'[a-z0-9][a-z0-9-]*', a.id):
        sys.exit('new-slide: the id must be lowercase letters, digits and hyphens (it is the URL hash and the CSS file name)')
    ex = existing()
    if any(e[2] == a.id for e in ex) or (ROOT / 'css' / 'slides' / f'{a.id}.css').exists():
        sys.exit(f'new-slide: id {a.id!r} already exists')
    if a.after:
        k = next((i for i, e in enumerate(ex) if e[2] == a.after), None)
        if k is None:
            sys.exit(f'new-slide: no slide with id {a.after!r} (--after)')
        lo = ex[k][0]
        hi = ex[k + 1][0] if k + 1 < len(ex) else lo + 20
        act = a.act if a.act is not None else (ex[k][3] or 1)
        if hi - lo < 2:
            sys.exit(f'new-slide: no free number between {ex[k][1]} and {ex[k + 1][1]}. Rename a few files to open a gap '
                     f'(for example +100 on everything after {a.after}), then run this again.')
        num = lo + 10 if hi - lo >= 20 else lo + (hi - lo) // 2
    else:
        num = (ex[-1][0] + 10) if ex else 100
        act = a.act if a.act is not None else ((ex[-1][3] if ex else 1) or 1)
    if not 1 <= act <= 5:
        sys.exit('new-slide: --act must be 1 to 5')
    title = a.title or a.id.replace('-', ' ').capitalize()
    text = TEMPLATE.format(sid=a.id, act=act, roman=ROMAN[act], title=title.replace('"', "'"))
    while True:                                   # O_EXCL: two agents scaffolding at once never share a file
        path = ROOT / 'slides' / f'{num:04d}-{a.id}.py'
        try:
            fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o644)
            break
        except FileExistsError:
            num += 1
    with os.fdopen(fd, 'w', encoding='utf-8') as f:
        f.write(text)
    css = ROOT / 'css' / 'slides' / f'{a.id}.css'
    css.touch(exist_ok=True)
    print(f'created slides/{path.name} and css/slides/{a.id}.css (act {act})')
    if not a.no_build:
        sys.exit(subprocess.call([sys.executable, str(ROOT / 'tools' / 'build.py')]))


if __name__ == '__main__':
    main()
