"""Slide #stmt-fraction. Generated once from the deck spec; edit this file directly from now on."""
from lib import *

ID = "stmt-fraction"
ACT = 1
APPENDIX = False

SLIDE = kstatement(ID,
    tc='T+04:51',
    title='Best value',
    act='02 Cheap',
    html='Not the top score.<br>The best <span class="mark" data-a="hl" style="--hd:1.2s">value</span>.',
    sub='DeepSeek V4.1 Flash: 45.0% at $0.68 a test. Claude Opus 5.5: 62.1% at $13.48.',
    source='Vals.ai Terminal-Bench 4.1, updated 17 Dec 2026, mini-SWE-agent harness',
    size=150,
    notes="""The honest catch: the cheap model scores lower on raw benchmarks. Twenty times cheaper per test, and the next act shows the harness closing the gap.""")
