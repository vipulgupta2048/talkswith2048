"""Slide #q-retrieval. Embeddings and rerankers as a retrieval pipeline, with the two leaderboard results under it."""
from lib import *

ID = "q-retrieval"
ACT = 2
APPENDIX = False

QW = ('<div class="ab qw-lock" data-a="fade" style="--i:1;right:128px;top:82px;display:flex;align-items:center;gap:14px">'
      '<img src="img/qwen/qwen-mark.svg" width="52" height="52" alt="Qwen logo">'
      '<span style="font-weight:800;font-size:34px;letter-spacing:-.5px;color:#f2f1ee">Qwen</span></div>\n')

S = 'fill="none" stroke="#fff" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"'
STEPS = [
    ('docs', 'your docs', 'text, image, video', f'<path d="M6 3h8l4 4v14H6z M14 3v4h4 M9 12h6M9 16h6" {S}/>', ''),
    ('emb', 'Embedding', 'Qwen3 (VL) Embedding', None, 'q'),
    ('vec', 'vectors', 'cut smaller', f'<rect x="3" y="3" width="18" height="18" rx="2" {S}/><rect x="6" y="6" width="12" height="12" rx="1.5" {S}/><rect x="9" y="9" width="6" height="6" rx="1" fill="#fff"/>', ''),
    ('top', 'top-K search', 'nearest matches', f'<circle cx="10.5" cy="10.5" r="6.5" {S}/><path d="m15.5 15.5 5 5" {S}/>', ''),
    ('rr', 'Reranker', 'Qwen3-Reranker', None, 'q'),
    ('ans', 'answer', 'with sources', f'<path d="M4 5h16v11H9l-5 4z M8 9h8M8 12.5h5" {S}/>', ''),
]
X0, STEP, CY = 258, 280.8, 460
nodes, arrows = '', ''
for k, (key, name, sub, path, q) in enumerate(STEPS):
    cx = round(X0 + k * STEP)
    body = ('<img src="img/qwen/qwen-mark-mono.svg" width="66" height="66" alt="">' if q else
            f'<svg viewBox="0 0 24 24" width="56" height="56" aria-hidden="true">{path}</svg>')
    nodes += (f'<div class="ab qp-n{" qp-q" if q else ""}" data-a="pop" style="--i:{2 + 2 * k};left:{cx - 135}px;top:{CY - 70}px">'
              f'<div class="qp-c">{body}</div><b>{name}</b><span>{sub}</span></div>\n')
    if k:
        arrows += f'<path d="M{cx - STEP + 84:.0f} {CY} L{cx - 86} {CY}" pathLength="1" data-a="draw" style="--i:{1 + 2 * k}"/>'

marked = arrows.replace('/>', ' marker-end="url(#qp-m)"/>')  # built outside the f-string: Python 3.11 allows no backslash there

STATS = [('#1', 'MTEB multilingual, 70.58', 'Qwen3-Embedding-8B, Jun 2025'),
         ('77.8', 'MMEB-V2, text + images + video', 'Qwen3-VL-Embedding-8B, Jan 2026'),
         ('0.6B · 4B · 8B', 'sizes, Apache 2.0', 'embedding and reranker')]
stats = ''.join(f'<div class="ab qp-s" data-a="rise" style="--i:{14 + k};left:{128 + k * 568}px;top:690px;width:528px">'
                f'<p class="qp-b">{b}</p><p class="qp-l">{l}</p><p class="qp-m">{m}</p></div>\n' for k, (b, l, m) in enumerate(STATS))

SLIDE = kslide(ID, "Embeddings and rerankers", "04 Qwen", "",
    QW + khead('Search and RAG: embed, then rerank', size=72)
    + f'<svg class="ab qp-arr" width="1920" height="1080" viewBox="0 0 1920 1080" style="left:0;top:0" aria-hidden="true">'
      f'<defs><marker id="qp-m" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0 0L10 5L0 10z" fill="#615ced"/></marker></defs>'
      + marked + '</svg>\n'
    + nodes + stats
    + src('qwenlm.github.io/blog/qwen3-embedding, 5 Jun 2025 · arXiv 2601.04720 (Qwen3-VL-Embedding and Reranker), Jan 2026'),
    """The quiet workhorses. Qwen3-Embedding turns your documents into vectors, a fast search finds the nearest matches, and Qwen3-Reranker re-scores the top few so the answer is grounded in the right sources.
Vectors can be cut to a smaller size (Matryoshka training): smaller and faster, or bigger and sharper. The 8B embedder was number 1 on the MTEB multilingual leaderboard at launch (70.58, June 2025). Qwen3-VL-Embedding puts text, images and video in one space: 77.8 on MMEB-V2.
All three sizes are Apache 2.0, so the whole RAG stack can run on your own servers.""")
