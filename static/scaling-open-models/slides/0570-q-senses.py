"""Slide #q-senses. Beyond text: the Qwen multimodal family today (omni, image, video, voice), one tile each."""
from lib import *

ID = "q-senses"
ACT = 2
APPENDIX = False

QW = ('<div class="ab qw-lock" data-a="fade" style="--i:1;right:128px;top:82px;display:flex;align-items:center;gap:14px">'
      '<img src="img/qwen/qwen-mark.svg" width="52" height="52" alt="Qwen logo">'
      '<span style="font-weight:800;font-size:34px;letter-spacing:-.5px;color:#f2f1ee">Qwen</span></div>\n')

S = 'fill="none" stroke="#fff" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"'
ICONS = {
    'omni': f'<circle cx="8" cy="12" r="5" {S}/><circle cx="8" cy="12" r="1.6" fill="#fff"/><path d="M15 8.5c1.2 1 1.2 6 0 7M18 6c2.4 2.4 2.4 9.6 0 12" {S}/>',
    'image': f'<rect x="3" y="4" width="18" height="16" rx="2.5" {S}/><path d="m3 17 5-5 4 4 3-3 6 6" {S}/><circle cx="16" cy="9" r="1.7" fill="#fff"/>',
    'video': f'<rect x="3" y="5" width="18" height="14" rx="2.5" {S}/><path d="M10 9v6l5-3z" fill="#fff"/><path d="M3 8.5h18M3 15.5h18" {S} stroke-opacity=".5"/>',
    'voice': f'<path d="M4 10v4M7.5 7v10M11 4v16M14.5 8v8M18 6v12M21 10v4" {S}/>',
}
TILES = [('omni', 'Omni', 'qwen3.8-omni-flash', 'text, image, audio and video in'),
         ('image', 'Image', 'qwen-image-3.0-pro', 'renders text down to 10&nbsp;px'),
         ('video', 'Video', 'wan3.0-video', 'clips up to 30&nbsp;s from text, image or audio'),
         ('voice', 'Voice', 'qwen-audio-3.1', 'speech to text, text to speech, live calls')]
tiles = ''
for k, (ic_, name, model, fact) in enumerate(TILES):
    x = 128 + k * 426
    tiles += (f'<div class="ab qm-tile" data-a="rise" style="--i:{k + 3};left:{x}px;top:380px;width:386px">'
              f'<div class="qm-ic"><svg viewBox="0 0 24 24" width="72" height="72" aria-hidden="true">{ICONS[ic_]}</svg></div>'
              f'<h3>{name}</h3><code>{model}</code><p>{fact}</p></div>\n')

SLIDE = kslide(ID, "Beyond text", "04 Qwen", "",
    QW + khead('Beyond text: it sees, hears, paints, speaks', size=64, w=1240)
    + '<img class="ab qm-capy" data-a="pop" style="--i:8;left:1452px;top:180px" src="img/qwen/capybara-camera.png" width="150" height="150" alt="Qwen capybara with a camera">\n'
    + '<img class="ab qm-capy" data-a="pop" style="--i:9;left:1626px;top:180px" src="img/qwen/capybara-music.png" width="150" height="150" alt="Qwen capybara with headphones">\n'
    + tiles
    + src('Alibaba Cloud Model Studio: Models and Newly released models pages (qwen3.8-omni-flash, qwen-image-3.0-pro, wan3.0-video, qwen-audio-3.1), read 19 Dec 2026'),
    """Qwen is not only text. Omni: one model that takes text, images, audio and video in (qwen3.8-omni-flash). Image: qwen-image-3.0-pro, known for rendering text, down to 10 pixel type.
Video: Wan 3.0 makes clips up to 30 seconds from text, image, video or audio input. Voice: the qwen-audio-3.1 line does speech recognition, text to speech and live voice chat.""")
