"""Slide #thanks. That's a wrap, with the QR code to the slides (same layout as Lights, Camera, Harness)."""
from lib import *

ID = "thanks"
ACT = 5
APPENDIX = False

SLIDE = kslide(ID, "Thank you", "The end · Q&amp;A", "", """
<div class="qr-frame tq-frame" data-a="pop" style="--i:1;left:128px;top:190px;width:660px;height:660px;padding:40px"><img src="img/qr-talk.png" width="580" height="580" style="width:580px;height:580px" alt="QR code that opens the slides for this talk"></div>
<div class="ab tq-text" style="left:900px;top:190px;width:892px;height:660px">
  <h1 data-a="rise" style="--i:2;font-size:150px">That’s a <span class="mark">wrap!</span></h1>
  <p class="lede" data-a="rise" style="--i:4">Scan the QR code to get the slides</p>
  <p class="lede" data-a="rise" style="--i:5">Vipul Gupta <span style="color:var(--blue-m)">/</span> Command Code<br>@vipulgupta2048</p>
</div>
""", """Thank you. Let the QR code land, then open questions. Before the talk, scan it once from the back of the room to check it opens and reads from there.""")
