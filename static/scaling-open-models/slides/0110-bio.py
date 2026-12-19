"""Slide #bio."""
from lib import *

ID = "bio"
ACT = 1
APPENDIX = False

# One switch for the second print: False = travel photo (Golden Gate), True = the old "Joined Command Code" card.
JOINED_CARD = False


# ------------------------------------------------------------------ 02 bio
# Prints land one after another after the click: delay = 100ms + --p x 450ms (css/slides.css). Before it, the bullets show.
prints = [  # (file, w, h, alt, caption, left, top, rotation, order). Three columns of two, 192 to ~800 so the joke line and the handle stay clear.
    ('img/proof/github-star-walk.jpg', 210, 279, 'Vipul crouching with a big smile and an open hand pointing at his yellow star, printed with his name, on the GitHub Stars walk of fame', 'GitHub Star', 752, 194, -2, 0),
    (('img/proof/mixster-commandcode-card.jpg', 345, 194, 'Announcement card: Vipul\u2019s portrait, a cross, and the Command Code logo', 'Joined Command Code') if JOINED_CARD else
     ('img/proof/travel-golden-gate-arms-up.jpg', 345, 194, 'Vipul grinning with both arms raised at golden hour, the Golden Gate Bridge glowing orange behind him', 'Golden Gate, golden hour')) + (1050, 194, 2, 1),
    ('img/proof/talk-gittogether-sep2025.jpg', 345, 226, 'Presenting to a full room at a GitTogether meetup, with the GitTogether banner behind', 'On Stage, Native Habitat', 1050, 490, -1.5, 2),
    ('img/proof/travel-cat-red-wall.jpg', 210, 280, 'Vipul in a quilted jacket smiling at the camera against a bright red wall, a tabby cat standing on his lap', 'Cat approved', 1483, 194, 2, 3),
    ('img/proof/github-universe-panel.jpg', 224, 149, 'Vipul sitting between two other panelists, laughing with a drink in his hand, at the GitHub Universe Campus Experts panel', 'Universe panel', 745, 572, 1.5, 4),
    ('img/proof/github-octocat-painting.jpg', 224, 149, 'Vipul smiling with his arms crossed next to a framed painting of the GitHub Octocat', 'With the Octocat', 1476, 572, -2, 5),
]

pr = ''.join(
    f'<figure class="print" style="--r:{r}deg;--p:{o};left:{l}px;top:{t}px;width:{w+28}px">'
    f'<img src="{f}" width="{w}" height="{h}" alt="{esc(a)}"><figcaption>{c}</figcaption></figure>\n'
    for f, w, h, a, c, l, t, r, o in prints)

SLIDE = slide("bio", "Hi, I\u2019m Vipul", chrome("Starring", "T+00:20") + f'''<div class="hero-disc" data-a="pop" style="--i:0" aria-hidden="true"></div>
<div class="hero" data-a="pop" style="--i:1"><img src="img/vipul.jpg" width="560" height="560" alt="Vipul Gupta speaking at a podium in a black turtleneck, gesturing with one hand"></div>
<h1 class="ab bio-name" data-a="rise" style="--i:3">Vipul <span class="mark">Gupta</span></h1>
<p class="ab mono bio-say" data-a="fade" style="--i:4">pronounced We-pull</p>
<ul class="ab bio-list">
<li class="g0" style="--k:0">Product Owner @ Command Code</li>
<li class="g0" style="--k:1">Prev, Ed Tech → Data Engg → IoT → Edge AI</li>
<li class="g0" style="--k:2">Started Mixster in 2018, got acquired.</li>
<li class="g0" style="--k:3">Google Cloud Architect</li>
<li class="gap bx fragment" data-f="1" style="--d:0ms">A decade contributing to open-source, GitHub Star</li>
<li class="bx fragment" data-f="1" style="--d:150ms">Running GitTogether India, 40k+ devs community</li>
<li class="bx fragment" data-f="1" style="--d:300ms">Past: PyDelhi, PyCon India (2018-23), GSoC ’18 ’19</li>
<li class="gap bx fragment" data-f="2" style="--d:0ms">Based in Terminal 3 and mentally in Bir, Himachal Pradesh</li>
<li class="bx fragment" data-f="2" style="--d:150ms">Actually from Jaipur, living in Noida</li>
</ul>
<span class="fragment bio-trigger" data-f="3" aria-hidden="true"></span>
{pr}<p class="ab mono bio-joke" data-a="fade" style="--i:14">Reviews cheesecake in every country I visit.</p>
''', '''WHO AM I (T+00:20, about 30 seconds). Nothing advances on its own. The slide opens with the first group of bullets on the right (job, Mixster, Google Cloud). Read the first two out loud, skim the rest.

CLICKS (3):
Click 1: the second group (open source, GitTogether, PyDelhi and PyCon).
Click 2: the third group, the human part (Terminal 3, Bir, Jaipur). Say it with a grin.
Click 3: the bullets dissolve and six photo prints land in their place, one after another. Talk over the prints.

"Hi everyone, I'm Vipul, pronounced We-pull. I'm a product owner at Command Code. Before that I spent years making hardware boards test themselves at balena, and a decade running open source communities: PyDelhi, GitTogether and more. Today: how coding agents grew up, one primitive at a time. Stick around for the end."

Bullets are his own words. Smile at the cheesecake line, then move straight on to the map.

SWITCH: the second print is a Golden Gate travel photo. Set JOINED_CARD = True at the top of slides/0110-bio.py to bring back the Joined Command Code card.

CHECK BEFORE THE TALK: if you have better stage photos, swap them in under img/proof/ and edit the prints list in slides/0110-bio.py.

DEMO: none.''')
