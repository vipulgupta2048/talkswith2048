"""Slide #akita. One Rails 8 app built by two models, scored on the same rubric (Akita on Rails)."""
from lib import *

ID = "akita"
ACT = 2
APPENDIX = False

SLIDE = kversus(ID,
    tc='',
    title='One Rails 8 app',
    act='03 Harness',
    head='One Rails 8 app, same rubric',
    sub='points out of 100, and what the whole build cost',
    left=('90', 'DeepSeek V4 Flash, open weights<br>$0.82 · 88 min', 'win'),
    right=('95', 'Claude Opus 5<br>$38.91 · 78 min', 'closed'),
    source='Akita on Rails, "LLM benchmarks: the latest DeepSeek V4", 22 Aug 2026',
    mid='vs',
    notes="""Same app, same rubric (the two runs used different harnesses, so say so if asked). Five points less, about 47 times cheaper. That five point gap is what the rest of this act closes: the harness, not a bigger model.""")
