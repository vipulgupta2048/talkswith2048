"""Slide #composio. Generated once from the deck spec; edit this file directly from now on."""
from lib import *

ID = "composio"
ACT = 2
APPENDIX = False

SLIDE = kbars(ID,
    tc='T+14:02',
    title='Harness bench',
    act='03 Harness',
    head='Same model, different harnesses',
    sub='Composio bench, 30 stateful tool-use tasks, all on DeepSeek V4 Pro',
    rows=[('Command Code', 60.0, '60.0%', 'win', '18/30'), ('Hermes, Pi, Cline', 56.7, '56.7%', 'open', '17/30'), ('Codex', 53.3, '53.3%', 'closed', '16/30'), ('DeepSeek’s own harness', 53.3, '53.3%', 'closed', '16/30'), ('Claude Code', 50.0, '50.0%', 'closed', '15/30')],
    source='composio.dev/bench/compare/harnesses, latest run 15 Oct 2026. On GPT-6 Astra, Command Code ties 2nd (75.9%), behind Cline.',
    top=400,
    maxv=65,
    wbar=950,
    notes="""Be precise: best on DeepSeek V4 Pro, two tasks ahead of DeepSeek's own harness. On GPT-6 Astra it ties second at 75.9%, behind Cline; say so if asked.""")
